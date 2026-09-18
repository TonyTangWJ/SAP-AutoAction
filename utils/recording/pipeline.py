"""Artifact writing and VBS input extraction."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from typing import Any, Iterable

from .models import SessionRecord


_ASSIGNMENT_PATTERN = re.compile(r'findById\("(?P<control_id>[^"]+)"\)\.(?P<operation>text|key|selected)\s*=\s*(?P<value>.+)$', re.IGNORECASE)


def _utc_now() -> str:
	return datetime.now(timezone.utc).isoformat()


class RecordingPipeline:
	"""Writes task artifacts independently from SAP GUI runtime control."""

	def __init__(self, task_directory: Path) -> None:
		self.task_directory = task_directory
		self.sessions_directory = task_directory / "sessions"
		self._timeline_file = task_directory / "timeline.jsonl"
		self.task_directory.mkdir(parents=True, exist_ok=True)
		self.sessions_directory.mkdir(exist_ok=True)
		self._timeline_file.write_text("", encoding="utf-8")

	def timeline(self, event: str, **details: str | int | None) -> None:
		payload: dict[str, str | int | None] = {"timestamp": _utc_now(), "event": event}
		payload.update(details)
		with self._timeline_file.open("a", encoding="utf-8") as stream:
			json.dump(payload, stream, ensure_ascii=False)
			stream.write("\n")

	def finalize(self, records: Iterable[SessionRecord], stop_reason: str) -> None:
		record_list = list(records)
		self._write_manifest(record_list, stop_reason)
		self._write_inputs(record_list)

	def _write_manifest(self, records: list[SessionRecord], stop_reason: str) -> None:
		connections = {record.connection_seq: {"connection_seq": record.connection_seq, "connection_name": record.connection_name} for record in records}
		manifest: dict[str, Any] = {
			"generated_at": _utc_now(), "stop_reason": stop_reason,
			"statistics": {"sessions_total": len(records), "sessions_failed": sum(record.error is not None for record in records)},
			"connections": list(connections.values()),
			"sessions": [{"record_id": record.record_id, "connection_seq": record.connection_seq, "session_seq": record.session_seq, "connection_name": record.connection_name, "runtime_session_name": record.session_name, "vbs_file": str(record.output_file.relative_to(self.task_directory)), "state": record.state.value, "start_time": record.start_time, "end_time": record.end_time, "error": record.error} for record in records],
		}
		(self.task_directory / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

	def _write_inputs(self, records: list[SessionRecord]) -> None:
		with (self.task_directory / "inputs.csv").open("w", newline="", encoding="utf-8-sig") as stream:
			writer = csv.DictWriter(stream, fieldnames=("session_id", "transaction", "control_id", "control_type", "operation", "sequence"))
			writer.writeheader()
			for record in records:
				for row in self._extract_inputs(record):
					writer.writerow(row)

	def _extract_inputs(self, record: SessionRecord) -> list[dict[str, str | int]]:
		if not record.output_file.is_file():
			return []
		try:
			content = record.output_file.read_text(encoding="utf-8-sig")
		except UnicodeDecodeError:
			content = record.output_file.read_text(encoding="mbcs")
		transaction = ""
		rows: list[dict[str, str | int]] = []
		for line in content.splitlines():
			match = _ASSIGNMENT_PATTERN.search(line)
			if match is None:
				continue
			control_id = match.group("control_id")
			operation = match.group("operation").lower()
			if control_id.lower().endswith("/okcd") and operation == "text":
				transaction = match.group("value").strip().strip('"')
			rows.append({"session_id": record.record_id, "transaction": transaction, "control_id": control_id, "control_type": control_id.rsplit("/", 1)[-1][:3], "operation": operation, "sequence": len(rows) + 1})
		return rows