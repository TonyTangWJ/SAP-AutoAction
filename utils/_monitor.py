"""通过 SAP GUI Scripting 监控当前会话状态栏消息。"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from multiprocessing import Event, Process, Queue
from multiprocessing.queues import Queue as QueueType
from multiprocessing.synchronize import Event as EventType
from pathlib import Path
from queue import Empty, Full
import sys
from typing import Any

try:
	from ._logger import MultiLevelLogger
except ImportError:
	sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
	from utils._logger import MultiLevelLogger


SAP_MESSAGE_TYPES = frozenset({"S", "W", "E", "I", "A"})
MAIN_LOG_MESSAGE_TYPES = frozenset({"S", "A"})
ERROR_LOG_MESSAGE_TYPES = frozenset({"E", "A"})
MAIN_LOG_FILENAME = "main"
POLL_INTERVAL_SECONDS = 0.5
CONNECTION_INDEX = 0
SESSION_INDEX = 0


@dataclass(frozen=True)
class StatusBarMessage:
	"""保存一次状态栏消息的结构化快照。"""

	observed_at: str
	message_type: str
	text: str
	message_id: str | None
	message_number: str | None
	message_parameters: tuple[str | None, ...]
	is_popup: bool | None
	long_text_supported: bool
	long_text: str | None


def _sap_property(component: Any, name: str, default: Any = None) -> Any:
	"""读取不同 SAP GUI 版本中可能不存在的 COM 属性。"""
	try:
		return getattr(component, name)
	except Exception:
		return default


def _current_status_bar(session: Any) -> Any:
	"""返回当前 SAP GUI 主窗口的状态栏控件。"""
	return session.findById("wnd[0]/sbar")


def _popup_text(component: Any) -> list[str]:
	"""递归收集长文本窗口及其子控件中可读取的文本。"""
	text_parts: list[str] = []
	text = _sap_property(component, "Text")
	if isinstance(text, str) and text.strip():
		text_parts.append(text.strip())
	children = _sap_property(component, "Children")
	child_count = _sap_property(children, "Count", 0)
	for index in range(child_count):
		text_parts.extend(_popup_text(children(index)))
	return text_parts


def _read_long_text(session: Any, status_bar: Any) -> tuple[bool, str | None]:
	"""双击状态栏；仅在长文本窗口出现后读取并关闭它。"""
	long_text_window = None
	try:
		status_bar.doubleClick()
		long_text_window = session.findById("wnd[1]", False)
		if long_text_window is None:
			return False, None
		text_parts = _popup_text(long_text_window)
		long_text = "\n".join(dict.fromkeys(text_parts))
		return True, long_text or None
	except Exception:
		return False, None
	finally:
		if long_text_window is not None:
			try:
				long_text_window.close()
			except Exception:
				pass


def _read_status_bar(session: Any) -> StatusBarMessage:
	"""读取状态栏；仅为 E/A 消息双击并读取长文本。"""
	status_bar = _current_status_bar(session)
	message_type = str(_sap_property(status_bar, "MessageType", ""))
	parameters = tuple(
		_sap_property(status_bar, f"MessageParameter{index}")
		for index in range(8)
	)
	if message_type in ERROR_LOG_MESSAGE_TYPES:
		long_text_supported, long_text = _read_long_text(session, status_bar)
	else:
		long_text_supported, long_text = False, None
	return StatusBarMessage(
		observed_at=datetime.now().astimezone().isoformat(timespec="seconds"),
		message_type=message_type,
		text=str(_sap_property(status_bar, "Text", "")),
		message_id=_sap_property(status_bar, "MessageId"),
		message_number=_sap_property(status_bar, "MessageNumber"),
		message_parameters=parameters,
		is_popup=_sap_property(status_bar, "MessageAsPopup"),
		long_text_supported=long_text_supported,
		long_text=long_text,
	)


def _find_session(connection_index: int, session_index: int) -> Any:
	"""连接至已启动 SAP GUI 的指定连接和会话。"""
	import win32com.client

	sap_gui = win32com.client.GetObject("SAPGUI")
	application = sap_gui.GetScriptingEngine
	return application.Children(connection_index).Children(session_index)


def _put_latest(output_queue: QueueType, message: StatusBarMessage) -> None:
	"""非阻塞地发送消息；消费者滞后时保留最新状态。"""
	try:
		output_queue.put_nowait(asdict(message))
	except Full:
		try:
			output_queue.get_nowait()
		except Empty:
			pass
		try:
			output_queue.put_nowait(asdict(message))
		except Full:
			pass


def _monitor_worker(
	stop_event: EventType,
	output_queue: QueueType,
	poll_interval_seconds: float,
	connection_index: int,
	session_index: int,
) -> None:
	"""在独立进程中轮询状态栏，并在内容变化时发送快照。"""
	import pythoncom

	pythoncom.CoInitialize()
	try:
		session = _find_session(connection_index, session_index)
		last_message: StatusBarMessage | None = None
		while not stop_event.is_set():
			try:
				message = _read_status_bar(session)
				if _message_content(message) != _message_content(last_message):
					_put_latest(output_queue, message)
					last_message = message
			except Exception as error:
				_put_latest(
					output_queue,
					StatusBarMessage(
						observed_at=datetime.now().astimezone().isoformat(timespec="seconds"),
						message_type="MONITOR_ERROR",
						text=str(error),
						message_id=None,
						message_number=None,
						message_parameters=(),
						is_popup=None,
						long_text_supported=False,
						long_text=None,
					),
				)
				return
			stop_event.wait(poll_interval_seconds)
	finally:
		pythoncom.CoUninitialize()


def _message_content(message: StatusBarMessage | None) -> tuple[Any, ...] | None:
	"""返回用于检测变化的内容，排除每次轮询都会变化的采集时间。"""
	if message is None:
		return None
	return (
		message.message_type,
		message.text,
		message.message_id,
		message.message_number,
		message.message_parameters,
		message.is_popup,
		message.long_text_supported,
		message.long_text,
	)


class SapStatusBarMonitor:
	"""管理 SAP 状态栏监控子进程，并向调用方提供结构化事件。"""

	def __init__(
		self,
		poll_interval_seconds: float = 0.5,
		connection_index: int = 0,
		session_index: int = 0,
	) -> None:
		"""配置轮询频率及需要监控的 SAP GUI 会话索引。"""
		if poll_interval_seconds <= 0:
			raise ValueError("poll_interval_seconds 必须大于 0")
		self._poll_interval_seconds = poll_interval_seconds
		self._connection_index = connection_index
		self._session_index = session_index
		self._stop_event = Event()
		self._output_queue: QueueType = Queue(maxsize=100)
		self._process: Process | None = None

	def start(self) -> None:
		"""启动监控进程；SAP GUI 必须已启动且已登录。"""
		if self._process is not None and self._process.is_alive():
			raise RuntimeError("监控进程已经在运行")
		self._stop_event.clear()
		self._process = Process(
			target=_monitor_worker,
			args=(
				self._stop_event,
				self._output_queue,
				self._poll_interval_seconds,
				self._connection_index,
				self._session_index,
			),
			name="SapStatusBarMonitor",
			daemon=True,
		)
		self._process.start()

	def get_message(self, timeout_seconds: float | None = None) -> dict[str, Any] | None:
		"""获取下一条变化消息；超时时返回 ``None``。"""
		try:
			return self._output_queue.get(timeout=timeout_seconds)
		except Empty:
			return None

	def stop(self, join_timeout_seconds: float = 5.0) -> None:
		"""请求子进程结束，并在超时后终止仍存活的进程。"""
		self._stop_event.set()
		if self._process is not None:
			self._process.join(join_timeout_seconds)
			if self._process.is_alive():
				self._process.terminate()
				self._process.join()
		self._process = None


def _log_status_message(
	logger: MultiLevelLogger,
	message: dict[str, Any],
	main_log_filename: str,
	detail_log_filename: str,
	error_log_filename: str,
) -> None:
	"""按消息类型将 SAP 状态栏消息路由至对应日志。"""
	message_type = message["message_type"]
	if message_type not in SAP_MESSAGE_TYPES:
		raise ValueError(f"不支持的 SAP 消息类型: {message_type!r}")
	message_parameters = [
		parameter for parameter in message["message_parameters"] if parameter is not None
	]
	public_message = (
		f"消息类型: {message_type or '无'} | "
		f"消息标识: {message['message_id'] or '无'}-{message['message_number'] or '无'} | "
		f"消息内容: {message['text'] or '无'}"
	)
	detail_message = (
		f"{public_message} | 消息参数: {message_parameters or '无'} | "
		f"是否弹窗: {message['is_popup'] if message['is_popup'] is not None else '无'} | "
		f"是否支持长文本: {'是' if message['long_text_supported'] else '否'}"
	)
	logger.log_detail(detail_log_filename, "info", detail_message)
	if message_type in MAIN_LOG_MESSAGE_TYPES:
		logger.log_main("info", public_message, main_log_filename)
	if message_type in ERROR_LOG_MESSAGE_TYPES:
		long_text = message["long_text"]
		if not message["long_text_supported"]:
			long_text = "状态栏双击后未打开长文本窗口或未读取到内容"
		error_message = (
			f"{public_message}\n"
			f"消息参数: {message_parameters or '无'}\n"
			f"是否弹窗: {message['is_popup'] if message['is_popup'] is not None else '无'}\n"
			f"是否支持长文本: {'是' if message['long_text_supported'] else '否'}\n"
			f"长文本具体内容: {long_text or '无'}"
		)
		logger.log_error(error_message, error_log_filename)


def create_monitor() -> SapStatusBarMonitor:
	"""使用模块默认设置创建监控器，调用方负责启动和停止。"""
	return SapStatusBarMonitor(
		poll_interval_seconds=POLL_INTERVAL_SECONDS,
		connection_index=CONNECTION_INDEX,
		session_index=SESSION_INDEX,
	)


def log_message(
	logger: MultiLevelLogger,
	message: dict[str, Any],
	detail_log_filename: str,
	error_log_filename: str,
) -> None:
	"""将一条 SAP 消息按规则写入日志，明细和错误日志名由调用方指定。"""
	_log_status_message(
		logger,
		message,
		MAIN_LOG_FILENAME,
		detail_log_filename,
		error_log_filename,
	)
