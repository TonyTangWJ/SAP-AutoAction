"""Native SAP GUI VBS recording for one session."""

from __future__ import annotations

from datetime import datetime, timezone
import os
from pathlib import Path
import shutil

from .models import SessionRecord, SessionState


def utc_now() -> str:
	"""Return an ISO-8601 UTC timestamp suitable for artifacts."""
	return datetime.now(timezone.utc).isoformat()


class SessionRecorder:
	"""Owns the native SAP recording switches for exactly one session."""

	def __init__(self, record: SessionRecord, sap_scripts_directory: Path | None = None) -> None:
		self.record = record
		self._sap_scripts_directory = sap_scripts_directory or self._default_scripts_directory()

	def start(self) -> None:
		if self.record.state is not SessionState.DISCOVERED:
			raise RuntimeError(f"无法从 {self.record.state.value} 启动录制")
		self.record.state = SessionState.STARTING
		try:
			self.record.output_file.parent.mkdir(parents=True, exist_ok=True)
			self.record.session_reference.RecordFile = self.record.output_file.name
			self.record.session_reference.Record = True
			self.record.start_time = utc_now()
			self.record.state = SessionState.RECORDING
		except Exception as error:
			self.record.state = SessionState.FAILED
			self.record.error = str(error)
			raise RuntimeError(f"无法启动会话 {self.record.record_id} 的 SAP 原生录制") from error

	def stop(self) -> None:
		if self.record.state not in (SessionState.RECORDING, SessionState.FAILED):
			return
		self.record.state = SessionState.STOPPING
		try:
			self.record.session_reference.Record = False
			self._move_recording_file()
		except Exception as error:
			self.record.error = str(error)
			self.record.state = SessionState.FAILED
		else:
			self.record.state = SessionState.CLOSED
		finally:
			self.record.end_time = utc_now()

	@staticmethod
	def _default_scripts_directory() -> Path:
		app_data = os.environ.get("APPDATA")
		if not app_data:
			raise RuntimeError("未设置 APPDATA，无法定位 SAP GUI Scripts 目录")
		return Path(app_data) / "SAP" / "SAP GUI" / "Scripts"

	def _move_recording_file(self) -> None:
		source_file = self._sap_scripts_directory / self.record.output_file.name
		if not source_file.is_file():
			raise FileNotFoundError(f"未找到 SAP 原生录制文件: {source_file}")
		shutil.move(str(source_file), str(self.record.output_file))