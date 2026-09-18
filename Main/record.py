"""录制 SAP GUI 操作，并导出 SAP 原生脚本及输入字段清单。"""

from __future__ import annotations

import csv
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import shutil
import sys
import time
from typing import Any

try:
	from ..utils._logon import logon
except ImportError:
	sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
	from utils._logon import logon


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "utils" / "config_record.json"
INPUT_ASSIGNMENT_PATTERN = re.compile(
	r'findById\("[^"]*/ctxt(?P<field>[^"]+)"\)\.text\s*=\s*"', re.IGNORECASE
)


@dataclass(frozen=True)
class RecordConfig:
	"""录制任务的服务器和输出目录配置。"""

	server_name: str
	record_directory: Path
	csv_directory: Path
	sap_gui_scripts_directory: Path


def _resolve_directory(value: Any, name: str) -> Path:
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
	return RecordConfig(
		server_name=server_name.strip(),
		record_directory=_resolve_directory(
			configuration.get("record_directory"), "record_directory"
		),
		csv_directory=_resolve_directory(
			configuration.get("csv_directory"), "csv_directory"
		),
		sap_gui_scripts_directory=_resolve_directory(
			configuration.get("sap_gui_scripts_directory"), "sap_gui_scripts_directory"
		),
	)


def _prompt_task_name() -> str | None:
	"""显示任务名输入框；取消或空任务名均不开始录制。"""
	from tkinter import Entry, Label, Tk, simpledialog

	class TaskNameDialog(simpledialog.Dialog):
		def body(self, parent: Any) -> Entry:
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
			if re.fullmatch(r"[A-Za-z0-9 -]+", task_name):
				return True
			self._error_message.config(text="仅可包含英文、数字、空格和连字符")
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


def _connection_is_open(connection: Any) -> bool:
	"""检查本次录制所属的 SAP GUI connection 是否仍可访问。"""
	try:
		connection.Children.Count
		return True
	except Exception:
		return False


def _move_record_file(source: Path, destination: Path) -> None:
	"""等待 SAP GUI 释放录制文件后移动它。"""
	deadline = time.monotonic() + 10
	while True:
		try:
			shutil.move(str(source), str(destination))
			return
		except PermissionError as error:
			if error.winerror != 32 or time.monotonic() >= deadline:
				raise
			time.sleep(0.2)


def _input_ids(record_file: Path) -> list[str]:
	"""从 SAP 原生 VBS 录制结果提取用户填写过的控件。"""
	content_bytes = record_file.read_bytes()
	for encoding in ("utf-8-sig", "utf-16", "utf-16-le", "mbcs"):
		try:
			content = content_bytes.decode(encoding)
			break
		except UnicodeDecodeError:
			continue
	else:
		content = content_bytes.decode("utf-8", errors="replace")
	seen: set[str] = set()
	input_fields: list[str] = []
	for match in INPUT_ASSIGNMENT_PATTERN.finditer(content):
		field_name = match.group("field")
		if field_name not in seen:
			seen.add(field_name)
			input_fields.append(field_name)
	return input_fields


def _write_csv_header(record_file: Path, csv_file: Path) -> None:
	"""按 VBS 中输入顺序写出用户填写过的控件 ID。"""
	csv_file.parent.mkdir(parents=True, exist_ok=True)
	with csv_file.open("w", newline="", encoding="utf-8-sig") as output_file:
		csv.writer(output_file).writerow(_input_ids(record_file))


def record(config_path: str | Path = DEFAULT_CONFIG_PATH) -> Path | None:
	"""登录配置服务器并录制操作；返回 VBS 路径，取消时返回 ``None``。"""
	config = load_config(config_path)
	task_name = _prompt_task_name()
	if task_name is None:
		return None
	session = logon(config.server_name)

	filename = f"{task_name}.vbs"
	server_directory_name = config.server_name
	record_file = config.record_directory / server_directory_name / filename
	generated_record_file = config.sap_gui_scripts_directory / filename
	csv_file = config.csv_directory / server_directory_name / f"{Path(filename).stem}.csv"
	recording_started = False
	session_closed = False
	connection = session.Parent
	try:
		session.RecordFile = filename
		session.Record = True
		recording_started = True
		print("正在录制 SAP 操作；关闭 SAP GUI 结束录制。")
		while _connection_is_open(connection):
			time.sleep(1)
		session_closed = True
	finally:
		if recording_started and not session_closed and _connection_is_open(connection):
			try:
				session.Record = False
			except Exception:
				pass

	if not recording_started or not generated_record_file.is_file():
		raise RuntimeError(
			f"SAP GUI 无法开始操作录制或未在默认脚本目录生成录制文件: {generated_record_file}"
		)
	if generated_record_file.resolve() != record_file.resolve():
		record_file.parent.mkdir(parents=True, exist_ok=True)
		_move_record_file(generated_record_file, record_file)
	_write_csv_header(record_file, csv_file)
	return record_file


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
		print(f"录制完成: {record_file}")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())