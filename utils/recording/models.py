"""Domain types for polling-based SAP GUI recording."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any


class SessionState(str, Enum):
	"""Lifecycle state of one discovered SAP GUI session."""

	DISCOVERED = "discovered"
	STARTING = "starting"
	RECORDING = "recording"
	STOPPING = "stopping"
	CLOSED = "closed"
	FAILED = "failed"


@dataclass(frozen=True)
class RuntimeSession:
	"""A session visible during one application scan."""

	runtime_key: str
	connection_key: str
	connection_name: str
	session_name: str
	connection: Any
	session: Any


@dataclass(frozen=True)
class RuntimeConnection:
	"""A connection visible during one application scan."""

	runtime_key: str
	connection_name: str
	connection: Any


@dataclass(frozen=True)
class RuntimeSnapshot:
	"""The complete set of sessions visible at a scan instant."""

	connections: dict[str, RuntimeConnection]
	sessions: dict[str, RuntimeSession]


@dataclass(frozen=True)
class ScanDelta:
	"""The lifecycle changes between two runtime snapshots."""

	created_connections: tuple[RuntimeConnection, ...]
	closed_connections: tuple[RuntimeConnection, ...]
	created_sessions: tuple[RuntimeSession, ...]
	closed_sessions: tuple[RuntimeSession, ...]
	current: RuntimeSnapshot


@dataclass
class SessionRecord:
	"""Persistent recorder-owned identity and mutable lifecycle data."""

	record_id: str
	connection_seq: int
	session_seq: int
	connection_key: str
	runtime_key: str
	connection_name: str
	session_name: str
	connection_reference: Any
	session_reference: Any
	output_file: Path
	state: SessionState
	start_time: str | None = None
	end_time: str | None = None
	error: str | None = None