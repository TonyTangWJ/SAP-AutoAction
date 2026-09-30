"""Execute recorded SAP GUI timelines with CSV input groups."""

from __future__ import annotations

from collections import defaultdict
import csv
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import sys
import time
from typing import Any, Iterable

try:
	from ..utils._logger import MultiLevelLogger
	from ..utils._logon import logon
except ImportError:
	sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
	from utils._logger import MultiLevelLogger
	from utils._logon import logon


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "utils" / "config_run.json"


@dataclass(frozen=True)
class RunConfig:
	"""Resolved configuration for a batch execution."""

	task_table_path: Path
	log_directory: Path
	result_path: Path
	input_placeholder: str
	property_replacements: dict[str, str]
	value_replacements: tuple[tuple[re.Pattern[str], str], ...]
	status_number_patterns: dict[str, re.Pattern[str]]
	status_message_types: frozenset[str]
	error_message_types: frozenset[str]
	session_ready_timeout_seconds: float


@dataclass(frozen=True)
class TaskDefinition:
	"""Locations of one task's timeline and input data."""

	task_name: str
	timeline_path: Path
	inputs_path: Path


@dataclass(frozen=True)
class TimelineEvent:
	"""One recorded SAP GUI operation."""

	connection: str
	event: str
	session: str | None
	control_id: str | None
	property_name: str | None
	value: str | list[str] | None


@dataclass(frozen=True)
class InputValue:
	"""A value supplied for one input-capable timeline event."""

	connection: str
	control_id: str
	text: str


@dataclass(frozen=True)
class StatusMessage:
	"""The status bar state observed after an SAP operation."""

	message_type: str
	text: str
	message_id: str
	message_number: str
	parameters: tuple[str, ...]
	is_popup: bool | None


def _resolve_path(value: object, name: str) -> Path:
	if not isinstance(value, str) or not value.strip():
		raise ValueError(f"config_run.json 必须提供非空 {name}")
	path = Path(os.path.expandvars(value.strip()))
	return path if path.is_absolute() else PROJECT_ROOT / path


def load_config(config_path: str | Path = DEFAULT_CONFIG_PATH) -> RunConfig:
	"""Load the batch runner configuration."""
	path = Path(config_path)
	try:
		with path.open(encoding="utf-8") as config_file:
			configuration = json.load(config_file)
	except FileNotFoundError as error:
		raise FileNotFoundError(f"找不到运行配置文件: {path}") from error
	except json.JSONDecodeError as error:
		raise ValueError(f"运行配置文件不是有效 JSON: {path}") from error

	raw_patterns = configuration.get("status_number_patterns", {})
	if not isinstance(raw_patterns, dict) or not all(
		isinstance(task_name, str) and isinstance(pattern, str)
		for task_name, pattern in raw_patterns.items()
	):
		raise ValueError("status_number_patterns 必须是 task_name 到正则表达式的对象")
	try:
		patterns = {
			task_name: re.compile(pattern)
			for task_name, pattern in raw_patterns.items()
		}
	except re.error as error:
		raise ValueError(f"status_number_patterns 含有无效正则: {error}") from error
	try:
		session_ready_timeout_seconds = float(configuration.get("session_ready_timeout_seconds", 30.0))
	except (TypeError, ValueError) as error:
		raise ValueError("session_ready_timeout_seconds 必须是数字") from error
	if session_ready_timeout_seconds <= 0:
		raise ValueError("session_ready_timeout_seconds 必须大于 0")
	input_placeholder = configuration.get("input_placeholder")
	if not isinstance(input_placeholder, str) or not input_placeholder.strip():
		raise ValueError("input_placeholder 必须是非空字符串")
	property_replacements = _replacement_values(
		configuration.get("property_replacements", {}), "property_replacements"
	)
	value_replacements = _value_replacements(configuration.get("value_replacements", {}))
	status_message_types = _message_types(
		configuration.get("status_message_types"), "status_message_types"
	)
	error_message_types = _message_types(
		configuration.get("error_message_types"), "error_message_types"
	)
	if not error_message_types.issubset(status_message_types):
		raise ValueError("error_message_types 必须是 status_message_types 的子集")
	return RunConfig(
		task_table_path=_resolve_path(configuration.get("task_table_path"), "task_table_path"),
		log_directory=_resolve_path(configuration.get("log_directory"), "log_directory"),
		result_path=_resolve_path(configuration.get("result_path"), "result_path"),
		input_placeholder=input_placeholder,
		property_replacements=property_replacements,
		value_replacements=value_replacements,
		status_number_patterns=patterns,
		status_message_types=status_message_types,
		error_message_types=error_message_types,
		session_ready_timeout_seconds=session_ready_timeout_seconds,
	)


def _message_types(value: object, name: str) -> frozenset[str]:
	if not isinstance(value, list) or not value:
		raise ValueError(f"{name} 必须是非空字符串列表")
	if not all(isinstance(item, str) and item.strip() for item in value):
		raise ValueError(f"{name} 必须是非空字符串列表")
	return frozenset(item.strip() for item in value)


def _replacement_values(value: object, name: str) -> dict[str, str]:
	if not isinstance(value, dict) or not all(
		isinstance(source, str) and source and isinstance(replacement, str) and replacement
		for source, replacement in value.items()
	):
		raise ValueError(f"{name} 必须是字符串到非空字符串的对象")
	return dict(value)


def _value_replacements(value: object) -> tuple[tuple[re.Pattern[str], str], ...]:
	replacements = _replacement_values(value, "value_replacements")
	try:
		return tuple(
			(re.compile(pattern), replacement)
			for pattern, replacement in replacements.items()
		)
	except re.error as error:
		raise ValueError(f"value_replacements 含有无效正则: {error}") from error


def load_tasks(task_table_path: Path) -> list[TaskDefinition]:
	"""Read the task table in its declared execution order."""
	try:
		with task_table_path.open(newline="", encoding="utf-8-sig") as task_file:
			rows = list(csv.DictReader(task_file))
	except FileNotFoundError as error:
		raise FileNotFoundError(f"找不到任务配置表: {task_table_path}") from error
	if not rows:
		raise ValueError(f"任务配置表为空: {task_table_path}")
	tasks: list[TaskDefinition] = []
	for row_number, row in enumerate(rows, start=2):
		try:
			task_name = _required_csv_value(row, "task_name", task_table_path, row_number)
			timeline_path = _task_path(row, "timeline_path", task_table_path, row_number)
			inputs_path = _task_path(row, "inputs_path", task_table_path, row_number)
		except KeyError as error:
			raise ValueError(f"任务配置表缺少列: {error.args[0]}") from error
		tasks.append(TaskDefinition(task_name, timeline_path, inputs_path))
	return tasks


def _required_csv_value(row: dict[str, str | None], name: str, path: Path, row_number: int) -> str:
	value = row[name]
	return value.strip() if value is not None else ""


def _task_path(row: dict[str, str | None], name: str, table_path: Path, row_number: int) -> Path:
	value = _required_csv_value(row, name, table_path, row_number)
	path = Path(value)
	return path if path.is_absolute() else PROJECT_ROOT / path


def load_timeline(path: Path) -> list[TimelineEvent]:
	"""Load and validate a task timeline."""
	events: list[TimelineEvent] = []
	try:
		lines = path.read_text(encoding="utf-8").splitlines()
	except FileNotFoundError as error:
		raise FileNotFoundError(f"找不到 timeline 文件: {path}") from error
	for line_number, line in enumerate(lines, start=1):
		if not line.strip():
			continue
		try:
			record = json.loads(line)
		except json.JSONDecodeError as error:
			raise ValueError(f"{path} 第 {line_number} 行不是有效 JSON") from error
		if not isinstance(record, dict):
			raise ValueError(f"{path} 第 {line_number} 行必须是 JSON 对象")
		connection = record.get("connection")
		event = record.get("event")
		if not isinstance(connection, str) or not connection.strip():
			raise ValueError(f"{path} 第 {line_number} 行缺少 connection")
		if not isinstance(event, str) or not event.strip():
			raise ValueError(f"{path} 第 {line_number} 行缺少 event")
		events.append(
			TimelineEvent(
				connection=connection,
				event=event,
				session=_optional_string(record.get("session")),
				control_id=_optional_string(record.get("control_id")),
				property_name=_optional_string(record.get("property")),
				value=_timeline_value(record.get("value")),
			)
		)
	if not events:
		raise ValueError(f"timeline 文件为空: {path}")
	return events


def _optional_string(value: object) -> str | None:
	if value is None:
		return None
	if not isinstance(value, str):
		raise ValueError("timeline 的字段值必须是字符串或 null")
	return value


def _timeline_value(value: object) -> str | list[str] | None:
	if value is None or isinstance(value, str):
		return value
	if isinstance(value, list) and len(value) == 2 and all(isinstance(item, str) for item in value):
		return value
	raise ValueError("timeline 的 value 必须是字符串、双字符串列表或 null")


def load_input_groups(path: Path) -> dict[str, list[InputValue]]:
	"""Load inputs grouped by GP while retaining CSV order."""
	groups: dict[str, list[InputValue]] = defaultdict(list)
	try:
		with path.open(newline="", encoding="utf-8-sig") as input_file:
			rows = csv.DictReader(input_file)
			if rows.fieldnames is None:
				raise ValueError(f"输入文件为空: {path}")
			for row_number, row in enumerate(rows, start=2):
				try:
					group = _required_csv_value(row, "GP", path, row_number)
					groups[group].append(InputValue(
						connection=_required_csv_value(row, "connection", path, row_number),
						control_id=_required_csv_value(row, "control_id", path, row_number),
						text=_required_csv_value(row, "text", path, row_number),
					))
				except KeyError as error:
					raise ValueError(f"输入文件缺少列: {error.args[0]}") from error
	except FileNotFoundError as error:
		raise FileNotFoundError(f"找不到 inputs 文件: {path}") from error
	if not groups:
		raise ValueError(f"输入文件没有数据: {path}")
	return dict(groups)


def bind_inputs(
	events: Iterable[TimelineEvent],
	values: Iterable[InputValue],
	config: RunConfig,
) -> list[TimelineEvent]:
	"""Bind GP inputs and apply configured property and value replacements."""
	events = list(events)
	input_texts = [value.text for value in values]
	timeline_text_event_count = sum(
		event.event == "recording" and event.property_name == "text" and isinstance(event.value, str)
		for event in events
	)
	if len(input_texts) != timeline_text_event_count:
		raise ValueError(
			"inputs.csv 的 text 数量与 timeline.jsonl 的 recording/text 事件数量不一致: "
			f"{len(input_texts)} != {timeline_text_event_count}"
		)
	input_iterator = iter(input_texts)
	bound_events: list[TimelineEvent] = []
	for event in events:
		value = event.value
		if event.event == "recording" and event.property_name == "text" and isinstance(value, str):
			value = next(input_iterator)
		property_name = config.property_replacements.get(event.property_name, event.property_name)
		if isinstance(value, str):
			for pattern, replacement in config.value_replacements:
				if pattern.search(value):
					value = replacement
					break
		bound_events.append(TimelineEvent(
			connection=event.connection,
			event=event.event,
			session=event.session,
			control_id=event.control_id,
			property_name=property_name,
			value=value,
		))
	return bound_events


class SapTimelineRunner:
	"""Run timeline events against currently open SAP GUI connections."""

	def __init__(
		self,
		config: RunConfig,
		logger: MultiLevelLogger,
		sessions: dict[tuple[str, str], Any],
		connections: dict[str, Any],
	) -> None:
		self._config = config
		self._logger = logger
		self._sessions = sessions
		self._connections = connections
		self._last_number: str | None = None

	def run_task_group(self, task: TaskDefinition, group: str, events: list[TimelineEvent]) -> None:
		detail_name = f"{task.task_name}_GP{group}"
		self._logger.log_main("info", f"开始执行任务 {task.task_name}，GP={group}", "main")
		self._logger.log_detail(detail_name, "info", f"开始执行任务 {task.task_name}")
		self._last_number = None
		last_recording_step = max(
			(step for step, event in enumerate(events, start=1) if event.event == "recording"),
			default=None,
		)
		for step, event in enumerate(events, start=1):
			if event.event != "recording":
				continue
			try:
				self._register_session(event.connection, event.session)
				session = self._session_for(event.connection, event.session)
				self._execute_event(session, event)
				if step == last_recording_step:
					continue
				self._wait_until_ready(session, event.connection, event.session)
				self._log_status(task.task_name, group, step, session, detail_name)
			except Exception as error:
				message = f"任务 {task.task_name}，GP={group}，步骤 {step} 执行失败: {error}"
				detail_message = f"任务 {task.task_name}，步骤 {step} 执行失败: {error}"
				self._logger.log_main("error", message, "main")
				self._logger.log_detail(detail_name, "error", detail_message)
				self._logger.log_error(f"[{detail_name}] {message}", "error")
				raise RuntimeError(message) from error
		self._logger.log_main("info", f"任务 {task.task_name}，GP={group} 执行完成", "main")
		self._logger.log_detail(detail_name, "info", f"任务 {task.task_name} 执行完成")

	def _register_session(self, recorded_connection: str, session_id: str | None) -> None:
		if session_id is None:
			raise RuntimeError(f"连接 {recorded_connection!r} 的 recording 事件缺少 session")
		key = (recorded_connection, session_id)
		if key in self._sessions:
			return
		try:
			connection = self._connections[recorded_connection]
		except KeyError as error:
			raise RuntimeError(f"连接 {recorded_connection!r} 未完成登录") from error
		session = self._wait_for_session(connection, recorded_connection, session_id)
		self._sessions[key] = session

	def _wait_for_session(self, connection: Any, recorded_connection: str, session_id: str) -> Any:
		session_index = _session_index(session_id)
		deadline = time.monotonic() + self._config.session_ready_timeout_seconds
		while time.monotonic() < deadline:
			try:
				session = connection.Children(session_index)
				if not bool(getattr(session, "Busy", False)) and session.findById("wnd[0]", False) is not None:
					return session
			except Exception:
				pass
		raise TimeoutError(
			f"连接 {recorded_connection!r} 的会话 {session_id!r} 在 "
			f"{self._config.session_ready_timeout_seconds} 秒内未就绪"
		)

	def _wait_until_ready(self, session: Any, recorded_connection: str, session_id: str | None) -> None:
		deadline = time.monotonic() + self._config.session_ready_timeout_seconds
		while time.monotonic() < deadline:
			try:
				if not bool(getattr(session, "Busy", False)):
					return
			except Exception:
				break
		else:
			raise TimeoutError(
				f"连接 {recorded_connection!r} 的会话 {session_id!r} 在 "
				f"{self._config.session_ready_timeout_seconds} 秒内仍处于忙碌状态"
			)

	def _session_for(self, recorded_connection: str, session_id: str | None) -> Any:
		if session_id is None:
			raise RuntimeError(f"连接 {recorded_connection!r} 的事件缺少 session")
		try:
			return self._sessions[(recorded_connection, session_id)]
		except KeyError as error:
			raise RuntimeError(
				f"连接 {recorded_connection!r} 的会话 {session_id!r} 未完成登录"
			) from error

	def _execute_event(self, session: Any, event: TimelineEvent) -> None:
		if event.control_id is None or event.property_name is None:
			return
		control = session.findById(event.control_id)
		value = self._resolved_value(event.value)
		member = getattr(control, event.property_name)
		if callable(member):
			if value is None:
				member()
			elif isinstance(value, list):
				member(*(self._method_argument(event.property_name, item) for item in value))
			else:
				member(self._method_argument(event.property_name, value))
		else:
			if value is None:
				raise ValueError(f"属性 {event.property_name} 缺少赋值")
			setattr(control, event.property_name, self._property_value(event.property_name, value))
			

	def _resolved_value(self, value: str | list[str] | None) -> str | list[str] | None:
		if not isinstance(value, str) or value != self._config.input_placeholder:
			return value
		if self._last_number is None:
			raise RuntimeError("遇到 <Num>，但当前 GP 尚未从状态栏捕获到业务号码")
		return self._last_number

	@staticmethod
	def _method_argument(property_name: str, value: str) -> Any:
		if property_name == "sendVKey":
			try:
				return int(value)
			except ValueError as error:
				raise ValueError(f"sendVKey 参数必须是整数: {value!r}") from error
		return value

	@staticmethod
	def _property_value(property_name: str, value: str) -> Any:
		if property_name == "caretPosition":
			try:
				return int(value)
			except ValueError as error:
				raise ValueError(f"caretPosition 必须是整数: {value!r}") from error
		return value

	def _log_status(self, task_name: str, group: str, step: int, session: Any, detail_name: str) -> None:
		status = self._read_status(session)
		if status is None or not status.message_type:
			return
		message = (
			f"任务 {task_name}，步骤 {step} 状态: "
			f"类型={status.message_type}，"
			f"内容={status.text or '无'}，参数={list(status.parameters) or '无'}，"
			f"弹窗={status.is_popup if status.is_popup is not None else '无'}"
		)
		self._logger.log_detail(detail_name, "info", message)
		if status.message_type in self._config.error_message_types:
			self._logger.log_error(message, "error")
		elif status.message_type in self._config.status_message_types:
			self._logger.log_main("info", message, "main")
		self._capture_number(task_name, status, detail_name)

	@staticmethod
	def _read_status(session: Any) -> StatusMessage | None:
		try:
			status_bar = session.findById("wnd[0]/sbar")
		except Exception:
			return None
		parameters = tuple(
			str(getattr(status_bar, f"MessageParameter{index}", ""))
			for index in range(8)
		)
		try:
			is_popup: bool | None = bool(status_bar.MessageAsPopup)
		except Exception:
			is_popup = None
		return StatusMessage(
			message_type=str(getattr(status_bar, "MessageType", "")),
			text=str(getattr(status_bar, "Text", "")),
			message_id=str(getattr(status_bar, "MessageId", "")),
			message_number=str(getattr(status_bar, "MessageNumber", "")),
			parameters=tuple(parameter for parameter in parameters if parameter),
			is_popup=is_popup,
		)

	def _capture_number(self, task_name: str, status: StatusMessage, detail_name: str) -> None:
		pattern = self._config.status_number_patterns.get(task_name)
		if pattern is None:
			return
		candidates = [("MessageParameter", parameter) for parameter in status.parameters]
		candidates.append(("Text", status.text))
		for source_name, source_text in candidates:
			match = pattern.search(source_text)
			if match is None:
				continue
			self._last_number = match.groupdict().get("number") or match.group(0)
			self._logger.log_detail(
				detail_name,
				"info",
				f"已从状态栏 {source_name} 捕获业务号码: {self._last_number}",
			)
			return


def _session_index(session_id: str) -> int:
	match = re.fullmatch(r"/app/con\[\d+\]/ses\[(\d+)\]", session_id)
	if match is None:
		raise ValueError(f"无效的 SAP session 标识: {session_id!r}")
	return int(match.group(1))


def open_timeline_sessions(
	timelines: Iterable[Iterable[TimelineEvent]],
	logger: MultiLevelLogger,
	sessions: dict[tuple[str, str], Any],
	connections: dict[str, Any],
) -> dict[tuple[str, str], Any]:
	"""Log in once for each recorded connection and retain its returned SAP session."""
	for events in timelines:
		for event in events:
			if event.event != "recording":
				continue
			if event.connection in connections:
				continue
			if event.session is None:
				raise ValueError(f"连接 {event.connection!r} 的首个事件缺少 session")
			server_name = re.sub(r"_\d{4}$", "", event.connection)
			logger.log_main("info", f"正在登录 SAP 连接 {event.connection}（系统: {server_name}）", "main")
			try:
				_, connection, session = logon(server_name)
			except Exception as error:
				message = f"无法登录 SAP 连接 {event.connection}（系统: {server_name}）: {error}"
				logger.log_error(message, "error")
				raise RuntimeError(message) from error
			connections[event.connection] = connection
			sessions[(event.connection, event.session)] = session
			logger.log_main("info", f"SAP 连接 {event.connection} 登录完成", "main")
	return sessions


def close_timeline_sessions(
	sessions: dict[tuple[str, str], Any],
	logger: MultiLevelLogger,
	suppress_warnings: bool = False,
) -> None:
	"""Close every SAP session created for one GP without masking its execution error."""
	for (recorded_connection, _), session in sessions.items():
		try:
			session.findById("wnd[0]").close()
		except Exception as error:
			if not suppress_warnings:
				logger.log_main(
					"warning",
					f"SAP 连接 {recorded_connection} 主窗口关闭失败或已关闭: {error}",
					"main",
				)
	for (recorded_connection, _), session in sessions.items():
		try:
			session.findById("wnd[1]/usr/btnSPOP-OPTION1").press()
			logger.log_main("info", f"SAP 连接 {recorded_connection} 会话已关闭", "main")
		except Exception as error:
			if not suppress_warnings:
				logger.log_main(
					"warning",
					f"SAP 连接 {recorded_connection} 关闭确认失败或无需确认: {error}",
					"main",
				)


def run(config_path: str | Path = DEFAULT_CONFIG_PATH) -> None:
	"""Run every configured task for every GP group in the task table."""
	config = load_config(config_path)
	task_events = [
		(task, load_timeline(task.timeline_path))
		for task in load_tasks(config.task_table_path)
	]
	for task, events in task_events:
		logger = MultiLevelLogger(str(config.log_directory), task.task_name)
		try:
			for group, values in load_input_groups(task.inputs_path).items():
				sessions: dict[tuple[str, str], Any] = {}
				connections: dict[str, Any] = {}
				group_completed = False
				try:
					open_timeline_sessions((events,), logger, sessions, connections)
					runner = SapTimelineRunner(config, logger, sessions, connections)
					runner.run_task_group(task, group, bind_inputs(events, values, config))
					group_completed = True
				except Exception as error:
					message = f"任务 {task.task_name}，GP={group} 执行失败，继续下一 GP: {error}"
					logger.log_main("error", message, "main")
					logger.log_error(message, "error")
				finally:
					close_timeline_sessions(sessions, logger, suppress_warnings=group_completed)
		finally:
			logger.close_all()


def main() -> int:
	try:
		run()
	except Exception as error:
		print(f"SAP 批量执行失败: {error}", file=sys.stderr)
		return 1
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
