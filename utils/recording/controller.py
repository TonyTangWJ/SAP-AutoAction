"""Top-level orchestration for polling-based multi-session recording."""

from __future__ import annotations

from pathlib import Path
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
		self._last_active_runtime_key: str | None = None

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
				self._record_active_session_change(delta.current)
				if managed_any_connection and not delta.current.connections:
					break
				time.sleep(self._poll_interval_seconds)
		finally:
			self._stop_all_open_sessions()
			self._pipeline.finalize(self._registry.records, "scope_sessions_ended")
		return self.task_directory

	def _apply_delta(self, delta: ScanDelta) -> None:
		for runtime_session in delta.created_sessions:
			record = self._registry.discover(runtime_session)
			self._pipeline.timeline("session_created", record_id=record.record_id, connection_seq=record.connection_seq)
			try:
				self._registry.recorder_for(record).start()
			except RuntimeError:
				self._pipeline.timeline(
					"recording_failed",
					record_id=record.record_id,
					connection_seq=record.connection_seq,
					error=record.error,
				)
			else:
				self._pipeline.timeline("recording_started", record_id=record.record_id, connection_seq=record.connection_seq)
		for runtime_session in delta.closed_sessions:
			record = self._registry.close(runtime_session.runtime_key)
			if record is None:
				continue
			self._stop_record(record)
			self._pipeline.timeline("session_closed", record_id=record.record_id, connection_seq=record.connection_seq)

	def _stop_all_open_sessions(self) -> None:
		for record in self._registry.records:
			if record.state is SessionState.RECORDING:
				self._stop_record(record)

	def _stop_record(self, record: SessionRecord) -> None:
		self._registry.recorder_for(record).stop()
		self._pipeline.timeline("recording_stopped", record_id=record.record_id, connection_seq=record.connection_seq)

	def _record_active_session_change(self, snapshot: RuntimeSnapshot) -> None:
		"""Best-effort active-session tracking; not required for lifecycle control."""
		try:
			active_session_id = str(self._application.ActiveSession.Id)
		except Exception:
			return
		active_key = next((runtime_key for runtime_key, session in snapshot.sessions.items() if session.session_name == active_session_id), None)
		if active_key is None or active_key == self._last_active_runtime_key:
			return
		self._last_active_runtime_key = active_key
		record = next((record for record in self._registry.records if record.runtime_key == active_key), None)
		if record is not None:
			self._pipeline.timeline("active_session_changed", record_id=record.record_id, connection_seq=record.connection_seq)