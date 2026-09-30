"""Native SAP GUI VBS recording for one session."""

from __future__ import annotations

from datetime import datetime, timezone

from .models import SessionRecord, SessionState


def session_is_ready(session: object) -> bool:
	"""Return whether SAP GUI accepts scripting calls for a session."""
	try:
		return not bool(getattr(session, "Busy"))
	except Exception:
		return False


def utc_now() -> str:
	"""Return an ISO-8601 UTC timestamp suitable for artifacts."""
	return datetime.now(timezone.utc).isoformat(timespec="seconds")


class SessionRecorder:
	"""Owns the native SAP recording switches for exactly one session."""

	def __init__(self, record: SessionRecord) -> None:
		self.record = record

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
			self.record.error = str(error)
			self.record.state = SessionState.CLOSED
			raise RuntimeError(f"无法启动会话 {self.record.record_id} 的 SAP 原生录制") from error

	def stop(self) -> None:
		if self.record.state is not SessionState.RECORDING:
			return
		try:
			self.record.session_reference.Record = False
		except Exception:
			pass
		finally:
			self.record.state = SessionState.CLOSED
			self.record.end_time = utc_now()

