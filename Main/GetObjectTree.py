"""Export the current SAP GUI session's object tree to JSON."""

from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG_FILE = PROJECT_ROOT / "utils" / "config_tree.json"
DEFAULT_LOG_DIRECTORY = PROJECT_ROOT / "logs"
DEFAULT_LOG_FILENAME = "GetObjectTree"
sys.path.insert(0, str(PROJECT_ROOT))

from utils._logger import MultiLevelLogger


class TreeExportConfig:
	"""Validated configuration for an SAP GUI object-tree export."""

	def __init__(
		self,
		output_file: Path,
		connection_index: int,
		session_index: int,
		server_names: tuple[str, ...],
		log_directory: Path,
		log_filename: str,
	) -> None:
		self.output_file = output_file
		self.connection_index = connection_index
		self.session_index = session_index
		self.server_names = server_names
		self.log_directory = log_directory
		self.log_filename = log_filename


def resolve_path(value: str) -> Path:
	"""Resolve a configuration path relative to the project root."""
	path = Path(value)
	return path if path.is_absolute() else PROJECT_ROOT / path


def load_config(config_file: Path) -> TreeExportConfig:
	"""Load and validate object-tree export settings from JSON."""
	try:
		with config_file.open("r", encoding="utf-8") as file:
			config = json.load(file)
	except FileNotFoundError as error:
		raise FileNotFoundError(f"Object-tree configuration does not exist: {config_file}") from error
	except json.JSONDecodeError as error:
		raise ValueError(f"Object-tree configuration is invalid JSON: {config_file}") from error

	if not isinstance(config, dict):
		raise ValueError("Object-tree configuration must be a JSON object.")
	try:
		connection_index = int(config["connection_index"])
		session_index = int(config["session_index"])
		configured_server_names = config["server_names"]
		log_filename = str(config.get("log_filename", DEFAULT_LOG_FILENAME)).strip()
		if connection_index < 0 or session_index < 0:
			raise ValueError("Connection and session indexes must be zero or greater.")
		if not isinstance(configured_server_names, list):
			raise ValueError("server_names must be a JSON array of server names.")
		server_names = tuple(
			str(server_name).strip() for server_name in configured_server_names
		)
		if not server_names or not all(server_names) or len(set(server_names)) != len(server_names):
			raise ValueError("server_names must contain unique, non-empty server names.")
		if not log_filename:
			raise ValueError("log_filename cannot be empty.")
		return TreeExportConfig(
			output_file=resolve_path(str(config["output_file"])),
			connection_index=connection_index,
			session_index=session_index,
			server_names=server_names,
			log_directory=resolve_path(str(config.get("log_directory", "logs"))),
			log_filename=log_filename,
		)
	except (KeyError, TypeError, ValueError) as error:
		raise ValueError(f"Object-tree configuration is invalid: {error}") from error


PROPERTY_NAMES = (
	"Id",
	"Type",
	"TypeAsNumber",
	"Name",
	"Text",
	"Tooltip",
	"Visible",
	"Changeable",
	"Enabled",
	"Required",
	"ReadOnly",
	"Focused",
	"Selected",
	"Value",
	"Key",
	"MessageType",
	"ScreenNumber",
	"Program",
	"Transaction",
	"Title",
	"Width",
	"Height",
	"Left",
	"Top",
)


def serializable_value(value: Any) -> str | int | float | bool | None:
	"""Convert a SAP COM property value into a JSON-compatible scalar."""
	if value is None or isinstance(value, (str, int, float, bool)):
		return value
	return str(value)


def read_properties(component: Any) -> tuple[dict[str, Any], dict[str, str]]:
	"""Read known SAP GUI properties without failing when one is unsupported."""
	properties: dict[str, Any] = {}
	property_errors: dict[str, str] = {}
	for property_name in PROPERTY_NAMES:
		try:
			properties[property_name] = serializable_value(getattr(component, property_name))
		except Exception as error:
			property_errors[property_name] = str(error)
	return properties, property_errors


def export_component(component: Any) -> dict[str, Any]:
	"""Recursively export one SAP GUI component and all of its children."""
	properties, property_errors = read_properties(component)
	node: dict[str, Any] = {"properties": properties, "children": []}
	if property_errors:
		node["property_errors"] = property_errors

	try:
		children = component.Children
		child_count = int(children.Count)
	except Exception as error:
		node["children_error"] = str(error)
		return node

	for index in range(child_count):
		try:
			node["children"].append(export_component(children(index)))
		except Exception as error:
			node["children"].append({"child_index": index, "error": str(error)})
	return node


def get_session(connection_index: int, session_index: int) -> Any:
	"""Return the requested SAP GUI session, whether logged in or not."""
	try:
		import win32com.client

		sap_gui = win32com.client.GetObject("SAPGUI")
		application = sap_gui.GetScriptingEngine
		return application.Children(connection_index).Children(session_index)
	except Exception as error:
		raise RuntimeError("Cannot connect to the requested SAP GUI session.") from error


def is_logged_on(session: Any) -> bool:
	"""Return whether the SAP GUI session belongs to an authenticated user."""
	try:
		return bool(str(session.Info.User).strip())
	except Exception:
		return False


def get_or_logon_session(
	connection_index: int, session_index: int, server_name: str
) -> Any:
	"""Use an authenticated session or log in through the shared logon module."""
	try:
		session = get_session(connection_index, session_index)
		if is_logged_on(session):
			return session
	except RuntimeError:
		pass

	try:
		sys.path.insert(0, str(PROJECT_ROOT))
		from utils._logon import logon

		return logon(server_name)
	except Exception as error:
		raise RuntimeError(f"Unable to log in to SAP server '{server_name}'.") from error


def export_object_tree(
	output_file: Path,
	connection_index: int,
	session_index: int,
	server_names: tuple[str, ...],
) -> Path:
	"""Export all configured authenticated SAP GUI sessions to ``output_file``."""
	payload: dict[str, Any] = {}
	for server_name in server_names:
		session = get_or_logon_session(connection_index, session_index, server_name)
		payload[server_name] = {
			"connection_index": connection_index,
			"session_index": session_index,
			"object_tree": export_component(session),
		}
	output_file.parent.mkdir(parents=True, exist_ok=True)
	with output_file.open("w", encoding="utf-8") as file:
		json.dump(payload, file, ensure_ascii=False, indent=2)
	return output_file


def main() -> int:
	log_filename = DEFAULT_LOG_FILENAME
	logger = MultiLevelLogger(
		log_base_dir=str(DEFAULT_LOG_DIRECTORY), script_name=DEFAULT_LOG_FILENAME
	)
	try:
		config = load_config(DEFAULT_CONFIG_FILE)
		log_filename = config.log_filename
		logger = MultiLevelLogger(
			log_base_dir=str(config.log_directory), script_name=config.log_filename
		)
		output_file = export_object_tree(
			config.output_file,
			config.connection_index,
			config.session_index,
			config.server_names,
		)
		logger.log_main_detail(
			"info",
			f"SAP object tree saved to: {output_file}; servers: {', '.join(config.server_names)}",
			config.log_filename,
			config.log_filename,
		)
	except (FileNotFoundError, RuntimeError, ValueError) as error:
		logger.log_main_detail_error(
			f"Unable to export SAP object tree: {error}",
			log_filename,
			log_filename,
			error_filename=log_filename,
		)
		return 1
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
