"""Top-level orchestration for polling-based multi-session recording."""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import time
from typing import Any

from .models import RuntimeSnapshot, ScanDelta, SessionRecord, SessionState
from .pipeline import RecordingPipeline
from .registry import SessionRegistry
from .scanner import SapRuntimeScanner


class RecorderController:
	"""Coordinates scanner, lifecycle registry, and artifact pipeline."""

	def __init__(self, application: Any, task_directory: Path, poll_interval_seconds: float) -> None:
		if poll_interval_seconds <= 0:
			raise ValueError("poll_interval_seconds 必须大于 0")
		self._application = application
		self._scanner = SapRuntimeScanner(application)
		self._pipeline = RecordingPipeline(task_directory)
		self._registry = SessionRegistry(self._pipeline.sessions_directory)
		self._poll_interval_seconds = poll_interval_seconds
		app_data = os.environ.get("APPDATA")
		if not app_data:
			raise RuntimeError("未设置 APPDATA，无法定位 SAP GUI Scripts 目录")
		self._sap_scripts_directory = Path(app_data) / "SAP" / "SAP GUI" / "Scripts"
		self._recorded_control_counts: dict[str, int] = {}
		self._vbs_signatures: dict[str, tuple[int, int]] = {}

	@property
	def task_directory(self) -> Path:
		return self._pipeline.task_directory

	def run(self) -> Path:
		"""Record until all discovered SAP GUI connections have closed."""
		managed_any_connection = False
		try:
			while True:
				delta = self._scanner.scan()
				if delta.current.connections:
					managed_any_connection = True
				self._apply_delta(delta)
				self._record_vbs_changes()
				if managed_any_connection and not delta.current.connections:
					break
				time.sleep(self._poll_interval_seconds)
		finally:
			self._stop_all_open_sessions()
			self._move_recording_files()
			self._pipeline.finalize(self._registry.records, "scope_sessions_ended")
		return self.task_directory

	def _apply_delta(self, delta: ScanDelta) -> None:
		for runtime_session in delta.created_sessions:
			record = self._registry.discover(runtime_session)
			self._pipeline.timeline("session_created", record)
			try:
				self._registry.recorder_for(record).start()
			except RuntimeError:
				self._pipeline.timeline("session_closed", record)
		for runtime_session in delta.closed_sessions:
			record = self._registry.close(runtime_session.runtime_key)
			if record is None:
				continue
			self._stop_record(record)
			self._pipeline.timeline("session_closed", record)

	def _stop_all_open_sessions(self) -> None:
		for record in self._registry.records:
			if record.state is SessionState.RECORDING:
				self._stop_record(record)

	def _stop_record(self, record: SessionRecord) -> None:
		self._registry.recorder_for(record).stop()
		self._record_vbs_changes(record)

	def _record_vbs_changes(self, record: SessionRecord | None = None) -> None:
		records = (record,) if record is not None else self._registry.records
		for current_record in records:
			vbs_file = self._sap_scripts_directory / current_record.record_id
			if not vbs_file.is_file():
				continue
			stat = vbs_file.stat()
			signature = (stat.st_mtime_ns, stat.st_size)
			if self._vbs_signatures.get(current_record.record_id) == signature:
				continue
			control_ids = self._pipeline.control_ids_in(vbs_file)
			previous_count = self._recorded_control_counts.get(current_record.record_id, 0)
			new_control_ids = control_ids[previous_count:]
			if new_control_ids:
				for control_id in new_control_ids:
					self._pipeline.timeline("recording", current_record, control_id)
			else:
				self._pipeline.timeline("recording", current_record)
			self._recorded_control_counts[current_record.record_id] = len(control_ids)
			self._vbs_signatures[current_record.record_id] = signature

	def _move_recording_files(self) -> None:
		for record in self._registry.records:
			source_file = self._sap_scripts_directory / record.record_id
			if source_file.is_file():
				shutil.move(str(source_file), str(record.output_file))