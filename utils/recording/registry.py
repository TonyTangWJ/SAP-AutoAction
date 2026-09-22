"""Recorder-owned identity allocation and session lifecycle registry."""

from __future__ import annotations

from pathlib import Path

from .models import RuntimeSession, SessionRecord, SessionState
from .recorder import SessionRecorder


class SessionRegistry:
	"""Maps transient scan keys to stable recorder-generated identities."""

	def __init__(self, sessions_directory: Path) -> None:
		self._sessions_directory = sessions_directory
		self._records_by_runtime_key: dict[str, SessionRecord] = {}
		self._records: list[SessionRecord] = []
		self._connection_sequences: dict[str, int] = {}
		self._session_sequences_by_connection_name: dict[str, int] = {}
		self._next_connection_sequence = 1
		self._next_session_sequence = 1

	@property
	def records(self) -> tuple[SessionRecord, ...]:
		return tuple(self._records)

	@property
	def has_managed_sessions(self) -> bool:
		"""Return whether the current scanner snapshot still contains a session."""
		return bool(self._records_by_runtime_key)

	def discover(self, runtime_session: RuntimeSession) -> SessionRecord:
		"""Allocate a fresh record ID for a newly visible runtime session."""
		connection_seq = self._connection_sequences.get(runtime_session.connection_key)
		if connection_seq is None:
			connection_seq = self._allocate_connection_sequence()
			self._connection_sequences[runtime_session.connection_key] = connection_seq
		session_seq = self._next_session_sequence
		self._next_session_sequence += 1
		connection_session_sequence = self._session_sequences_by_connection_name.get(runtime_session.connection_name, 0) + 1
		self._session_sequences_by_connection_name[runtime_session.connection_name] = connection_session_sequence
		record = SessionRecord(
			record_id=f"SAPREC{session_seq:04d}.VBS",
			connection_seq=connection_seq,
			session_seq=session_seq,
			connection_key=runtime_session.connection_key,
			runtime_key=runtime_session.runtime_key,
			connection_name=runtime_session.connection_name,
			connection=f"{runtime_session.connection_name}_{connection_session_sequence:04d}",
			session_name=runtime_session.session_name,
			connection_reference=runtime_session.connection,
			session_reference=runtime_session.session,
			output_file=self._sessions_directory / f"SAPREC{session_seq:04d}.VBS",
			state=SessionState.DISCOVERED,
		)
		self._records_by_runtime_key[runtime_session.runtime_key] = record
		self._records.append(record)
		return record

	def close(self, runtime_key: str) -> SessionRecord | None:
		"""Remove a no-longer-visible runtime session and retain its history."""
		return self._records_by_runtime_key.pop(runtime_key, None)

	def recorder_for(self, record: SessionRecord) -> SessionRecorder:
		return SessionRecorder(record)

	def _allocate_connection_sequence(self) -> int:
		sequence = self._next_connection_sequence
		self._next_connection_sequence += 1
		return sequence