"""Unit tests for polling recording components without SAP GUI."""

from __future__ import annotations

import tempfile
from pathlib import Path
import unittest

from utils.recording.models import SessionRecord, SessionState
from utils.recording.pipeline import RecordingPipeline
from utils.recording.registry import SessionRegistry
from utils.recording.scanner import SapRuntimeScanner


class _Children:
	def __init__(self, values: list[object]) -> None:
		self.values = values

	@property
	def Count(self) -> int:
		return len(self.values)

	def __call__(self, index: int) -> object:
		return self.values[index]


class _Session:
	def __init__(self, identifier: str) -> None:
		self.Id = identifier


class _Connection:
	def __init__(self, identifier: str, sessions: list[_Session]) -> None:
		self.Id = identifier
		self.Description = identifier
		self.Children = _Children(sessions)


class _Application:
	def __init__(self, connections: list[_Connection]) -> None:
		self.Children = _Children(connections)


class RecordingTests(unittest.TestCase):
	def test_scanner_and_registry_allocate_new_id_after_runtime_id_reuse(self) -> None:
		session = _Session("ses[0]")
		connection = _Connection("con[0]", [session])
		application = _Application([connection])
		scanner = SapRuntimeScanner(application)
		with tempfile.TemporaryDirectory() as temporary_directory:
			registry = SessionRegistry(Path(temporary_directory))
			created = scanner.scan().created_sessions
			first = registry.discover(created[0])
			application.Children.values = []
			closed = scanner.scan().closed_sessions
			registry.close(closed[0].runtime_key)
			application.Children.values = [connection]
			second = registry.discover(scanner.scan().created_sessions[0])
		self.assertEqual(first.record_id, "session_0001")
		self.assertEqual(second.record_id, "session_0002")
		self.assertEqual(first.connection_seq, second.connection_seq)

	def test_pipeline_extracts_text_key_and_selected_assignments(self) -> None:
		with tempfile.TemporaryDirectory() as temporary_directory:
			task_directory = Path(temporary_directory)
			pipeline = RecordingPipeline(task_directory)
			vbs_file = pipeline.sessions_directory / "session_0001.vbs"
			vbs_file.write_text(
				' session.findById("wnd[0]/tbar[0]/okcd").text = "VA01"\n'
				' session.findById("wnd[0]/usr/txtVBAK-AUART").text = "OR"\n'
				' session.findById("wnd[0]/usr/ctxtVBAK-VKORG").key = "1000"\n'
				' session.findById("wnd[0]/usr/chkVBAK-TEST").selected = True\n',
				encoding="utf-8",
			)
			record = SessionRecord(
				record_id="session_0001", connection_seq=1, session_seq=1,
				connection_key="con[0]", runtime_key="con[0]|ses[0]",
				connection_name="QAS", session_name="ses[0]", connection_reference=None,
				session_reference=None, output_file=vbs_file, state=SessionState.CLOSED,
			)
			pipeline.finalize([record], "scope_sessions_ended")
			inputs = (task_directory / "inputs.csv").read_text(encoding="utf-8-sig")
		self.assertIn("session_0001,VA01,wnd[0]/usr/txtVBAK-AUART,txt,text,2", inputs)
		self.assertIn("session_0001,VA01,wnd[0]/usr/ctxtVBAK-VKORG,ctx,key,3", inputs)
		self.assertIn("session_0001,VA01,wnd[0]/usr/chkVBAK-TEST,chk,selected,4", inputs)


if __name__ == "__main__":
	unittest.main()