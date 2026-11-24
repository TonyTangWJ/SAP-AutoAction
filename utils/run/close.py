"""Close SAP GUI sessions created by the batch runner."""

from typing import Any

from .._logger import MultiLevelLogger


def close_timeline_sessions(
	sessions: dict[tuple[str, str], Any],
	logger: MultiLevelLogger,
	suppress_warnings: bool = False,
) -> None:
	"""Close every SAP session created for one GP without masking its execution error."""
	for (recorded_connection, _), session in sessions.items():
		try:
			session.findById("wnd[0]").close()
		except Exception as error:
			if not suppress_warnings:
				logger.log_main(
					"warning",
					f"SAP 连接 {recorded_connection} 主窗口关闭失败或已关闭: {error}",
					"main",
				)
	for (recorded_connection, _), session in sessions.items():
		try:
			session.findById("wnd[1]/usr/btnSPOP-OPTION1").press()
			logger.log_main("info", f"SAP 连接 {recorded_connection} 会话已关闭", "main")
		except Exception as error:
			if not suppress_warnings:
				logger.log_main(
					"warning",
					f"SAP 连接 {recorded_connection} 关闭确认失败或无需确认: {error}",
					"main",
				)
