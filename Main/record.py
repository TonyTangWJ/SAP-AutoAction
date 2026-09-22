"""启动轮询式 SAP GUI 多 Session 原生 VBS 录制。"""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import shutil
import sys

try:
	from ..utils._logon import logon
	from ..utils.recording.controller import RecorderController
except ImportError:
	sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
	from utils._logon import logon
	from utils.recording.controller import RecorderController


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "utils" / "config_record.json"


@dataclass(frozen=True)
class RecordConfig:
	"""录制任务的服务器和 JSON 输出目录配置。"""

	server_name: str
	record_directory: Path
	poll_interval_seconds: float = 1.0


def _resolve_directory(value: object, name: str) -> Path:
	"""解析配置中的目录；相对路径按项目根目录处理。"""
	if not isinstance(value, str) or not value.strip():
		raise ValueError(f"config_record.json 必须提供非空 {name}")
	path = Path(os.path.expandvars(value.strip()))
	return path if path.is_absolute() else PROJECT_ROOT / path


def load_config(config_path: str | Path = DEFAULT_CONFIG_PATH) -> RecordConfig:
	"""加载录制配置；``server_name`` 必须是唯一的服务器名称。"""
	path = Path(config_path)
	try:
		with path.open(encoding="utf-8") as config_file:
			configuration = json.load(config_file)
	except FileNotFoundError as error:
		raise FileNotFoundError(f"找不到录制配置文件: {path}") from error
	except json.JSONDecodeError as error:
		raise ValueError(f"录制配置文件不是有效 JSON: {path}") from error

	server_name = configuration.get("server_name")
	if not isinstance(server_name, str) or not server_name.strip():
		raise ValueError("config_record.json 必须且只能填写一个非空 server_name")
	try:
		poll_interval_seconds = float(configuration.get("poll_interval_seconds", 1.0))
	except (TypeError, ValueError) as error:
		raise ValueError("config_record.json 的 poll_interval_seconds 必须是数字") from error
	if poll_interval_seconds <= 0:
		raise ValueError("config_record.json 的 poll_interval_seconds 必须大于 0")
	return RecordConfig(
		server_name=server_name.strip(),
		record_directory=_resolve_directory(
			configuration.get("record_directory"), "record_directory"
		),
		poll_interval_seconds=poll_interval_seconds,
	)


def _prompt_task_name() -> str | None:
	"""显示任务名输入框；取消或空任务名均不开始录制。"""
	from tkinter import Entry, Label, Tk, simpledialog

	class TaskNameDialog(simpledialog.Dialog):
		def body(self, parent: object) -> Entry:
			Label(parent, text="请输入本次任务名称：").grid(row=0, column=0, padx=8, pady=8)
			self._entry = Entry(parent, width=40)
			self._entry.grid(row=1, column=0, padx=8, pady=(0, 8))
			self._error_message = Label(parent, fg="red")
			self._error_message.grid(row=2, column=0, padx=8, pady=(0, 8))
			self.wm_attributes("-topmost", True)
			self.lift()
			self.focus_force()
			return self._entry

		def validate(self) -> bool:
			task_name = self._entry.get().strip()
			if re.fullmatch(r"[^<>:\"/\\|?*\x00-\x1f]+", task_name):
				return True
			self._error_message.config(text="任务名不能包含 Windows 路径非法字符")
			return False

		def apply(self) -> None:
			self.result = self._entry.get().strip()

	root = Tk()
	root.withdraw()
	try:
		task_name = TaskNameDialog(root, "SAP 操作录制").result
	finally:
		root.destroy()
	return task_name.strip() if task_name and task_name.strip() else None


def record(config_path: str | Path = DEFAULT_CONFIG_PATH) -> Path | None:
	"""登录配置服务器并录制应用内所有动态发现的 SAP 会话。"""
	config = load_config(config_path)
	task_name = _prompt_task_name()
	if task_name is None:
		return None
	application, _, _ = logon(config.server_name)
	controller = RecorderController(
		application=application,
		task_directory=config.record_directory / task_name,
		poll_interval_seconds=config.poll_interval_seconds,
	)
	return controller.run()


def _move_recording_file(record_directory: Path) -> int:
	"""Move SAP-generated VBS files into the completed task's sessions directory."""
	app_data = os.environ.get("APPDATA")
	if not app_data:
		raise RuntimeError("未设置 APPDATA，无法定位 SAP GUI Scripts 目录")
	source_directory = Path(app_data) / "SAP" / "SAP GUI" / "Scripts"
	target_directory = record_directory / "sessions"
	target_directory.mkdir(parents=True, exist_ok=True)
	moved_files = 0
	for source_file in source_directory.glob("SAPREC*.VBS"):
		shutil.move(str(source_file), str(target_directory / source_file.name))
		moved_files += 1
	return moved_files


def main() -> int:
	"""运行 SAP 操作录制工具。"""
	try:
		record_file = record()
	except Exception as error:
		print(f"无法开始 SAP 操作录制: {error}", file=sys.stderr)
		return 1
	if record_file is None:
		print("已取消 SAP 操作录制。")
	else:
		try:
			_move_recording_file(record_file)
		except (OSError, RuntimeError) as error:
			print(f"无法移动 SAP 原生录制文件: {error}", file=sys.stderr)
			return 1
		print(f"录制完成: {record_file}")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())