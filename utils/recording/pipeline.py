"""Artifact writing and VBS input extraction."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from typing import Any, Iterable

from .models import SessionRecord


_TEXT_ASSIGNMENT_PATTERN = re.compile(r'findById\("[^"]+"\)\.text\s*=\s*(?P<value>.+)$', re.IGNORECASE)
_CONTROL_PATTERN = re.compile(r'findById\("(?P<control_id>[^"]+)"\)', re.IGNORECASE)


def _utc_now() -> str:
	return datetime.now(timezone.utc).isoformat(timespec="seconds")


class RecordingPipeline:
	"""Writes task artifacts independently from SAP GUI runtime control."""

	def __init__(self, task_directory: Path) -> None:
		self.task_directory = task_directory
		self.sessions_directory = task_directory / "sessions"
		self._timeline_file = task_directory / "timeline.jsonl"
		self.task_directory.mkdir(parents=True, exist_ok=True)
		self.sessions_directory.mkdir(exist_ok=True)
		self._timeline_file.write_text("", encoding="utf-8")

	def timeline(self, event: str, record: SessionRecord, control_id: str | None = None) -> None:
		payload: dict[str, str | None] = {"connection": record.connection, "event": event, "session_id": record.record_id, "control_id": control_id}
		with self._timeline_file.open("a", encoding="utf-8") as stream:
			json.dump(payload, stream, ensure_ascii=False)
			stream.write("\n")

	def control_ids_in(self, vbs_file: Path) -> list[str]:
		control_ids: list[str] = []
		for line in self._read_vbs_lines(vbs_file):
			match = _CONTROL_PATTERN.search(line)
			if match is not None:
				control_ids.append(match.group("control_id"))
		return control_ids

	def finalize(self, records: Iterable[SessionRecord], stop_reason: str) -> None:
		record_list = list(records)
		self._write_manifest(record_list, stop_reason)
		self._write_inputs(record_list)

	def _write_manifest(self, records: list[SessionRecord], stop_reason: str) -> None:
		connections = {record.connection: {"connection": record.connection} for record in records}
		manifest: dict[str, Any] = {
			"generated_at": _utc_now(), "stop_reason": stop_reason,
			"statistics": {"sessions_total": len(records), "sessions_failed": sum(record.error is not None for record in records)},
			"connections": list(connections.values()),
			"sessions": [{"record_id": record.record_id, "connection": record.connection, "session_seq": record.session_seq, "runtime_session_name": record.session_name, "vbs_file": str(record.output_file.relative_to(self.task_directory)), "state": record.state.value, "start_time": record.start_time, "end_time": record.end_time, "error": record.error} for record in records],
		}
		(self.task_directory / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

	def _write_inputs(self, records: list[SessionRecord]) -> None:
		with (self.task_directory / "inputs.csv").open("w", newline="", encoding="utf-8-sig") as stream:
			writer = csv.DictWriter(stream, fieldnames=("connection", "session_id", "text"))
			writer.writeheader()
			for record in records:
				for row in self._extract_inputs(record):
					writer.writerow(row)

	def _extract_inputs(self, record: SessionRecord) -> list[dict[str, str]]:
		rows: list[dict[str, str]] = []
		for line in self._read_vbs_lines(record.output_file):
			match = _TEXT_ASSIGNMENT_PATTERN.search(line)
			if match is None:
				continue
			rows.append({"connection": record.connection, "session_id": record.record_id, "text": match.group("value").strip().strip('"')})
		return rows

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