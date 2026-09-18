"""执行 Template/COM 中的 SAP GUI COM 自动化命令。"""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
from types import ModuleType
from typing import Any, Callable


PROJECT_ROOT = Path(__file__).resolve().parents[1]
COMMAND_DIRECTORY = PROJECT_ROOT / "Template" / "COM"
SERVER_NAME = "ECC DEV"
sys.path.insert(0, str(PROJECT_ROOT))

from utils._logon import logon


def load_command(command_path: Path) -> Callable[[Any], None]:
	"""加载 COM 命令文件中的 ``run(session)`` 函数。"""
	specification = importlib.util.spec_from_file_location(command_path.stem, command_path)
	if specification is None or specification.loader is None:
		raise ValueError(f"无法加载 COM 命令: {command_path}")
	module = importlib.util.module_from_spec(specification)
	specification.loader.exec_module(module)
	return _command_entry_point(module, command_path)


def _command_entry_point(module: ModuleType, command_path: Path) -> Callable[[Any], None]:
	command = getattr(module, "run", None)
	if not callable(command):
		raise ValueError(f"COM 命令必须定义 run(session): {command_path}")
	return command


def find_commands() -> list[Path]:
	"""返回 COM 命令目录内全部可执行的 Python 文件。"""
	if not COMMAND_DIRECTORY.is_dir():
		raise FileNotFoundError(f"COM 命令目录不存在: {COMMAND_DIRECTORY}")
	return sorted(
		path for path in COMMAND_DIRECTORY.glob("*.py") if not path.name.startswith("_")
	)


def main() -> int:
	"""登录 SAP，并在同一 GUI 会话中顺序执行 COM 命令。"""
	try:
		commands = find_commands()
		if not commands:
			print(f"未找到可执行的 COM 命令: {COMMAND_DIRECTORY}")
			return 0
		_, _, session = logon(SERVER_NAME)
	except (FileNotFoundError, RuntimeError, TimeoutError, ValueError) as error:
		print(f"无法准备 SAP COM 命令执行: {error}", file=sys.stderr)
		return 1

	failed_commands = 0
	for command_path in commands:
		try:
			print(f"开始执行 COM 命令: {command_path.stem}")
			load_command(command_path)(session)
			print(f"COM 命令执行完成: {command_path.stem}")
		except Exception as error:
			failed_commands += 1
			print(f"COM 命令执行失败 [{command_path.stem}]: {error}", file=sys.stderr)
			break

	return 0 if failed_commands == 0 else 1


if __name__ == "__main__":
	raise SystemExit(main())