"""通过 SAP GUI Scripting 启动并登录 SAP 系统。"""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import subprocess
import time
from typing import Any


DEFAULT_CONFIG_PATH = Path(__file__).resolve().with_name("config_logon.json")


@dataclass(frozen=True)
class SapLogonConfig:
	"""单个 SAP 系统的登录配置。"""

	connection_name: str
	client: str
	username: str
	password: str
	language: str = "ZH"


class SapLogon:
	"""使用 SAP Logon 和 SAP GUI Scripting 登录指定系统。"""

	def __init__(
		self,
		config_path: str | Path = DEFAULT_CONFIG_PATH,
		startup_timeout_seconds: float | None = None,
		poll_interval_seconds: float | None = None,
	) -> None:
		self._config_path = Path(config_path)
		configured_timeout, configured_poll_interval = self._load_timing_settings()
		self._startup_timeout_seconds = (
			configured_timeout if startup_timeout_seconds is None else startup_timeout_seconds
		)
		self._poll_interval_seconds = (
			configured_poll_interval if poll_interval_seconds is None else poll_interval_seconds
		)
		if self._startup_timeout_seconds <= 0:
			raise ValueError("startup_timeout_seconds 必须大于 0")
		if self._poll_interval_seconds <= 0:
			raise ValueError("poll_interval_seconds 必须大于 0")

	def logon(self, server_name: str) -> tuple[Any, Any, Any]:
		"""启动 SAP Logon，登录配置中的服务器并返回 application、连接和会话。"""
		config = self._load_config(server_name)
		application = self._get_or_start_application()
		connection = self._open_connection(application, config.connection_name)
		session = self._wait_for_session(connection)
		self._enter_credentials(session, config)
		main_window = session.findById("wnd[0]")
		main_window.maximize()
		main_window.setFocus()
		return application, connection, session

	def _load_config(self, server_name: str) -> SapLogonConfig:
		try:
			with self._config_path.open(encoding="utf-8") as config_file:
				servers = json.load(config_file)["servers"]
		except FileNotFoundError as error:
			raise FileNotFoundError(f"找不到 SAP 配置文件: {self._config_path}") from error
		except (json.JSONDecodeError, KeyError, TypeError) as error:
			raise ValueError(f"SAP 配置文件格式无效: {self._config_path}") from error

		server = servers.get(server_name)
		if not isinstance(server, dict):
			raise ValueError(f"配置中不存在服务器: {server_name}")
		configured_username = str(server.get("username", ""))
		configured_password = str(server.get("password", ""))
		if not configured_username or not configured_password:
			raise ValueError("请在 SAP 配置文件中提供用户名和密码")
		try:
			return SapLogonConfig(
				connection_name=str(server["connection_name"]),
				client=str(server["client"]),
				username=configured_username,
				password=configured_password,
				language=str(server.get("language", "ZH")),
			)
		except KeyError as error:
			raise ValueError(f"服务器 {server_name} 缺少配置项: {error.args[0]}") from error

	def _load_timing_settings(self) -> tuple[float, float]:
		try:
			with self._config_path.open(encoding="utf-8") as config_file:
				configuration = json.load(config_file)
			startup_timeout_seconds = float(configuration["startup_timeout_seconds"])
			poll_interval_seconds = float(configuration["poll_interval_seconds"])
		except FileNotFoundError as error:
			raise FileNotFoundError(f"找不到 SAP 配置文件: {self._config_path}") from error
		except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
			raise ValueError(f"SAP 配置文件格式无效: {self._config_path}") from error
		return startup_timeout_seconds, poll_interval_seconds

	def _get_or_start_application(self) -> Any:
		try:
			return self._get_application()
		except Exception:
			self._start_sap_logon()
			deadline = time.monotonic() + self._startup_timeout_seconds
			while time.monotonic() < deadline:
				try:
					return self._get_application()
				except Exception:
					time.sleep(self._poll_interval_seconds)
			raise TimeoutError("SAP Logon 启动超时，请确认 SAP GUI 已安装且已启用 Scripting")

	@staticmethod
	def _get_application() -> Any:
		import win32com.client

		sap_gui = win32com.client.GetObject("SAPGUI")
		application = win32com.client.Dispatch(sap_gui.GetScriptingEngine)
		_ = application.Children.Count
		return application

	@staticmethod
	def _start_sap_logon() -> None:
		for executable in (
			Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "SAP" / "FrontEnd" / "SAPgui" / "saplogon.exe",
			Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "SAP" / "FrontEnd" / "SAPgui" / "saplogon.exe",
		):
			if executable.is_file():
				subprocess.Popen([str(executable)], close_fds=True)
				return
		raise FileNotFoundError("未找到 saplogon.exe，请安装 SAP GUI 或在 Windows 中配置标准安装路径")

	@staticmethod
	def _open_connection(application: Any, connection_name: str) -> Any:
		try:
			return application.OpenConnection(connection_name, True)
		except Exception as error:
			raise RuntimeError(f"无法打开 SAP 服务器连接: {connection_name}") from error

	def _wait_for_session(self, connection: Any) -> Any:
		deadline = time.monotonic() + self._startup_timeout_seconds
		while time.monotonic() < deadline:
			if connection.Children.Count:
				import win32com.client

				session = win32com.client.Dispatch(connection.Children(0))
				_ = session.findById("wnd[0]")
				return session
			time.sleep(self._poll_interval_seconds)
		raise TimeoutError("SAP 登录窗口打开超时")

	@staticmethod
	def _enter_credentials(session: Any, config: SapLogonConfig) -> None:
		try:
			session.findById("wnd[0]/usr/txtRSYST-MANDT").text = config.client
			session.findById("wnd[0]/usr/txtRSYST-BNAME").text = config.username
			session.findById("wnd[0]/usr/pwdRSYST-BCODE").text = config.password
			session.findById("wnd[0]/usr/txtRSYST-LANGU").text = config.language
			session.findById("wnd[0]").sendVKey(0)
			SapLogon._handle_multiple_logon(session)
		except Exception as error:
			raise RuntimeError("无法填写 SAP 登录信息，请确认 SAP GUI Scripting 已启用") from error

	@staticmethod
	def _handle_multiple_logon(session: Any) -> None:
		"""多端登录时保留其他会话，并继续当前登录。"""
		continue_logon = session.findById("wnd[1]/usr/radMULTI_LOGON_OPT2", False)
		if continue_logon is None:
			return
		continue_logon.select()
		session.findById("wnd[1]/tbar[0]/btn[0]").press()


def logon(server_name: str) -> tuple[Any, Any, Any]:
	"""使用默认配置登录 SAP，并返回 application、连接和 GUI 会话。"""
	return SapLogon().logon(server_name)

