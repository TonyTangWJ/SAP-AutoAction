"""Polling discovery of SAP GUI connections and sessions."""

from __future__ import annotations

from typing import Any

from .models import RuntimeConnection, RuntimeSession, RuntimeSnapshot, ScanDelta
from .recorder import session_is_ready


def _string_property(component: Any, property_name: str, fallback: str) -> str:
	try:
		value = getattr(component, property_name)
	except Exception:
		return fallback
	return str(value) if value is not None else fallback


class SapRuntimeScanner:
	"""Discovers SAP GUI runtime changes through successive snapshots only."""

	def __init__(self, application: Any) -> None:
		self._application = application
		self._previous = RuntimeSnapshot(connections={}, sessions={})

	def scan(self) -> ScanDelta:
		"""Return newly visible and no-longer-visible sessions."""
		current = self._take_snapshot()
		previous_connection_keys = set(self._previous.connections)
		current_connection_keys = set(current.connections)
		previous_session_keys = set(self._previous.sessions)
		current_session_keys = set(current.sessions)
		delta = ScanDelta(
			created_connections=tuple(current.connections[key] for key in sorted(current_connection_keys - previous_connection_keys)),
			closed_connections=tuple(self._previous.connections[key] for key in sorted(previous_connection_keys - current_connection_keys)),
			created_sessions=tuple(current.sessions[key] for key in sorted(current_session_keys - previous_session_keys)),
			closed_sessions=tuple(self._previous.sessions[key] for key in sorted(previous_session_keys - current_session_keys)),
			current=current,
		)
		self._previous = current
		return delta

	def _take_snapshot(self) -> RuntimeSnapshot:
		connections: dict[str, RuntimeConnection] = {}
		sessions: dict[str, RuntimeSession] = {}
		try:
			connection_count = int(self._application.Children.Count)
		except Exception:
			return RuntimeSnapshot(connections=connections, sessions=sessions)
		for connection_index in range(connection_count):
			try:
				connection = self._application.Children(connection_index)
				connection_key = _string_property(connection, "Id", f"connection-index-{connection_index}")
				connection_name = _string_property(connection, "Description", connection_key)
				session_count = int(connection.Children.Count)
			except Exception:
				continue
			connections[connection_key] = RuntimeConnection(connection_key, connection_name, connection)
			for session_index in range(session_count):
				try:
					session = connection.Children(session_index)
					if not session_is_ready(session):
						previous_session = self._previous_session_at(connection_key, session_index)
						if previous_session is not None:
							sessions[previous_session.runtime_key] = previous_session
						continue
					session_key = _string_property(session, "Id", "")
				except Exception:
					continue
				if not session_key:
					continue
				runtime_key = f"{connection_key}|{session_key}"
				sessions[runtime_key] = RuntimeSession(
					runtime_key,
					connection_key,
					connection_name,
					session_index,
					session_key,
					connection,
					session,
				)
		return RuntimeSnapshot(connections=connections, sessions=sessions)

	def _previous_session_at(self, connection_key: str, session_index: int) -> RuntimeSession | None:
		for session in self._previous.sessions.values():
			if session.connection_key == connection_key and session.session_index == session_index:
				return session
		return None