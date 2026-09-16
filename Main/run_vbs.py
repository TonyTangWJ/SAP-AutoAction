"""Run SAP VBS automation tasks listed in ``Template/VBS/Task_VBS.csv``."""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
import json
from pathlib import Path
import subprocess
import sys
from typing import Any, Sequence


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_FILE = PROJECT_ROOT / "utils" / "config_vbs.json"
REQUIRED_COLUMNS = {"task_name", "vbs_file_path", "data_file_path"}


@dataclass(frozen=True)
class VbsTask:
	"""One task specified by a row in the task CSV."""

	name: str
	script_path: Path
	data_path: Path | None


def resolve_path(value: str, base_directory: Path) -> Path:
	"""Resolve an absolute path or a path relative to the supplied directory."""
	path = Path(value.strip())
	return path if path.is_absolute() else base_directory / path


def load_config(config_file: Path = CONFIG_FILE) -> dict[str, Any]:
	"""Load the VBS runner configuration from JSON."""
	if not config_file.is_file():
		raise FileNotFoundError(f"VBS configuration does not exist: {config_file}")

	with config_file.open("r", encoding="utf-8") as file:
		config = json.load(file)
	if not isinstance(config, dict):
		raise ValueError("VBS configuration must be a JSON object.")

	return config


def load_tasks(task_file: Path, vbs_directory: Path) -> list[VbsTask]:
	"""Load and validate executable task rows from a UTF-8 CSV file."""
	if not task_file.is_file():
		raise FileNotFoundError(f"Task CSV does not exist: {task_file}")

	tasks: list[VbsTask] = []
	with task_file.open("r", encoding="utf-8-sig", newline="") as csv_file:
		reader = csv.DictReader(csv_file)
		field_names = set(reader.fieldnames or [])
		missing_columns = REQUIRED_COLUMNS - field_names
		if missing_columns:
			raise ValueError(
				"Task CSV is missing required column(s): "
				+ ", ".join(sorted(missing_columns))
			)

		for line_number, row in enumerate(reader, start=2):
			if not any((value or "").strip() for value in row.values()):
				continue

			name = (row["task_name"] or "").strip() or f"row {line_number}"
			script_value = (row["vbs_file_path"] or "").strip()
			data_value = (row["data_file_path"] or "").strip()
			if not script_value:
				raise ValueError(f"Task '{name}' at CSV line {line_number} has no VBS path.")

			tasks.append(
				VbsTask(
					name=name,
					script_path=resolve_path(script_value, vbs_directory),
					data_path=resolve_path(data_value, task_file.parent) if data_value else None,
				)
			)

	return tasks


def run_task(task: VbsTask, script_host: str, script_host_arguments: Sequence[str]) -> int:
	"""Run one VBS script synchronously and return its Windows Script Host exit code."""
	if not task.script_path.is_file():
		print(f"[{task.name}] VBS script does not exist: {task.script_path}", file=sys.stderr)
		return 1
	if task.data_path is not None and not task.data_path.is_file():
		print(f"[{task.name}] Data file does not exist: {task.data_path}", file=sys.stderr)
		return 1

	command = [script_host, *script_host_arguments, str(task.script_path)]
	if task.data_path is not None:
		command.append(str(task.data_path))

	print(f"Starting task: {task.name}")
	try:
		completed_process = subprocess.run(command, check=False)
	except FileNotFoundError:
		print("cscript.exe was not found. Run this program on Windows with Windows Script Host.", file=sys.stderr)
		return 1

	if completed_process.returncode == 0:
		print(f"Completed task: {task.name}")
	else:
		print(
			f"Task failed ({completed_process.returncode}): {task.name}",
			file=sys.stderr,
		)
	return completed_process.returncode


def parse_arguments(arguments: Sequence[str] | None = None) -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Run VBS tasks defined in a CSV file.")
	parser.add_argument(
		"--task-file",
		type=Path,
		help="Task CSV path. Overrides the task_file value in config_vbs.json.",
	)
	parser.add_argument(
		"--continue-on-error",
		action="store_true",
		help="Continue with later tasks after a task fails.",
	)
	return parser.parse_args(arguments)


def main(arguments: Sequence[str] | None = None) -> int:
	args = parse_arguments(arguments)
	try:
		config = load_config()
		task_file = args.task_file or resolve_path(str(config["task_file"]), PROJECT_ROOT)
		vbs_directory = resolve_path(str(config["vbs_directory"]), PROJECT_ROOT)
		script_host = str(config.get("script_host", "cscript.exe"))
		script_host_arguments = config.get("script_host_arguments", ["//nologo"])
		if not isinstance(script_host_arguments, list) or not all(
			isinstance(argument, str) for argument in script_host_arguments
		):
			raise ValueError("script_host_arguments must be a JSON array of strings.")
		tasks = load_tasks(task_file, vbs_directory)
	except (FileNotFoundError, KeyError, ValueError, json.JSONDecodeError) as error:
		print(f"Unable to load VBS configuration or tasks: {error}", file=sys.stderr)
		return 1

	if not tasks:
		print(f"No executable tasks found in: {task_file}")
		return 0

	completed_tasks = 0
	failed_tasks = 0
	for task in tasks:
		return_code = run_task(task, script_host, script_host_arguments)
		completed_tasks += 1
		if return_code != 0:
			failed_tasks += 1
			if not (args.continue_on_error or config.get("continue_on_error", False)):
				break

	succeeded_tasks = completed_tasks - failed_tasks
	skipped_tasks = len(tasks) - completed_tasks
	print(
		f"Finished: {succeeded_tasks} succeeded, {failed_tasks} failed, "
		f"{skipped_tasks} skipped."
	)
	return 0 if failed_tasks == 0 else 1


if __name__ == "__main__":
	raise SystemExit(main())
