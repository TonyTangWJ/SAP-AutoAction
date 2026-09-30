"""Artifact writing and VBS input extraction."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import re

from .models import SessionRecord


_VBS_OPERATION_PATTERN = re.compile(
	r'findById\("(?P<control_id>[^"]+)"\)\.(?P<property>\w+)(?:(?P<assignment>\s*=\s*)(?P<value>.*)|(?:\s+(?P<method_value>.*))?)$',
	re.IGNORECASE,
)


class RecordingPipeline:
	"""Writes task artifacts independently from SAP GUI runtime control."""

	def __init__(self, task_directory: Path) -> None:
		self.task_directory = task_directory
		self.sessions_directory = task_directory / "sessions"
		self._timeline_file = task_directory / "timeline.jsonl"
		self.task_directory.mkdir(parents=True, exist_ok=True)
		self.sessions_directory.mkdir(exist_ok=True)
		self._timeline_file.write_text("", encoding="utf-8")

	def timeline(self, event: str, record: SessionRecord, control_id: str | None = None, property_name: str | None = None, value: str | None = None) -> None:
		payload: dict[str, str | None] = {
			"connection": record.connection,
			"event": event,
			"session": record.session_name,
			"control_id": control_id,
			"property": property_name,
			"value": value,
		}
		with self._timeline_file.open("a", encoding="utf-8") as stream:
			json.dump(payload, stream, ensure_ascii=False)
			stream.write("\n")

	def vbs_operations_in(self, vbs_file: Path) -> list[tuple[str, str, str | list[str] | None]]:
		operations: list[tuple[str, str, str | list[str] | None]] = []
		for line in self._read_vbs_lines(vbs_file):
			match = _VBS_OPERATION_PATTERN.search(line)
			if match is not None:
				if match.group("assignment") is not None:
					value = match.group("value").strip().strip('"')
				else:
					raw_value = match.group("method_value")
					values = next(csv.reader([raw_value])) if raw_value else []
					value = values if len(values) == 2 else raw_value.strip().strip('"') if raw_value else None
				operations.append((match.group("control_id"), match.group("property"), value))
		return operations

	def finalize(self) -> None:
		self._write_inputs()

	def _write_inputs(self) -> None:
		with (self.task_directory / "inputs.csv").open("w", newline="", encoding="utf-8-sig") as stream:
			writer = csv.DictWriter(stream, fieldnames=("GP", "connection", "control_id", "text"))
			writer.writeheader()
			for line in self._timeline_file.read_text(encoding="utf-8").splitlines():
				event = json.loads(line)
				if event.get("property") != "text":
					continue
				control_id = event.get("control_id")
				value = event.get("value")
				if not isinstance(control_id, str) or not isinstance(value, str):
					continue
				writer.writerow({"GP": "0", "connection": event["connection"], "control_id": self._input_control_id(control_id), "text": value})

	def _input_control_id(self, control_id: str) -> str:
		last_segment = control_id.rsplit("/", 1)[-1]
		return last_segment[4:] if last_segment.startswith("ctxt") else last_segment

	def _read_vbs_lines(self, vbs_file: Path) -> list[str]:
		if not vbs_file.is_file():
			return []
		try:
			return vbs_file.read_text(encoding="utf-8-sig").splitlines()
		except UnicodeDecodeError:
			try:
				return vbs_file.read_text(encoding="utf-16").splitlines()
			except UnicodeDecodeError:
				return vbs_file.read_text(encoding="mbcs").splitlines()