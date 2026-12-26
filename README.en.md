# SAP-AutoAction

[简体中文](README.md) | English

SAP-AutoAction is a Windows automation tool built on SAP GUI Scripting. It records SAP GUI interactions into editable task data and replays them in batches using tasks and input groups configured in CSV files. During playback, it can log in to SAP as needed, reuse sessions, and record execution logs and SAP status-bar messages.

## Features

- **Record interactions**: Discover SAP GUI sessions and save GUI operations to `timeline.jsonl` and `inputs.csv`.
- **Batch playback**: Read a task table, substitute recorded text with values from `GP` input groups, and replay the timeline.
- **Logging and status handling**: Create task logs and configure property/value replacements and SAP status-message handling.
- **SAP API lookup skill**: `.github/skills/sap-api-lookup/` helps Copilot look up SAP GUI Scripting API objects, methods, properties, events, and enumerations. It consults the local index first and reads only the relevant line range from the API reference.

## Requirements

- Windows
- Python 3.10 or later
- SAP GUI for Windows with SAP GUI Scripting enabled
- Python dependencies listed in `requirements.txt`
- Access to an SAP system and authorized SAP credentials

## Enabling SAP GUI Scripting

1. **Enable it in the SAP GUI client**: Log in to SAP to open an SAP GUI window, press `Alt+F12`, and select **Options** → **Accessibility & Scripting** → **Scripting**. Check **Enable scripting**. Menu labels may differ slightly by SAP GUI version or language.
2. **Check the SAP system settings**: Scripting may also be restricted by SAP system configuration, including parameters such as `sapgui/user_scripting`, `sapgui/user_scripting_per_user`, or read-only settings. If the client option is unavailable or SAP still reports that scripting is disabled, ask your SAP Basis administrator to check the system policy. Do not change production system parameters yourself.
3. **Reconnect and verify**: Save the client option, reconnect to SAP, and retry the recording or playback command.

## Configuration

Before running the tool, review `utils/config_SYS.json`, `utils/config_record.json`, and `utils/config_run.json`:

- `config_SYS.json`: SAP connection name, client, language, and login credentials. The connection name must match the one in SAP Logon.
- `config_record.json`: `server_name` and the recording output directory.
- `config_run.json`: batch playback paths, input replacements, session wait, and SAP status-message handling. See the parameter reference below.

Never commit real passwords to version control. Remove real credentials before sharing or committing the project; preferably keep local credentials in a protected configuration file that is excluded from version control. Only run this tool against SAP systems and data you are authorized to use.

Relative paths in the configuration are resolved from the project root. The default task table is `Template/RUN/Task_Run.csv`, and the recording output directory is `Recordings`.

### `config_run.json` parameter reference

| Parameter | Purpose |
| --- | --- |
| `task_table_path` | Path to the batch task CSV. Tasks run in CSV row order; each row's `task_name` and `parent_file_path` identify its recording directory. |
| `log_directory` | Root directory for logs. The runner creates main, task/input-group detail, and error logs beneath it. |
| `result_path` | Result-directory path. It is currently loaded and resolved, but the runner does not use it to write result files; changing it does not affect where existing logs or recordings are written. |
| `input_placeholder` | Exact placeholder used in a timeline for a dynamic business number. On playback it is replaced with a number previously captured from the SAP status bar for the current input group; execution fails if no number has been captured. |
| `property_replacements` | Maps recorded property/method names to names used during playback. For example, `selectContextMenuItem` can map to `selectContextMenuItemByText`. |
| `value_replacements` | Replaces timeline string values that match configured regular expressions. Rules are checked in configuration order; the first match replaces the entire value. |
| `session_ready_timeout_seconds` | Maximum number of seconds to wait for an SAP session to become ready or stop being busy. Must be greater than zero. |
| `status_message_types` | SAP status-bar message types to write to the main log, except types listed in `error_message_types`, which are routed to the error log. Common types include `S` (success), `W` (warning), `E` (error), `I` (information), and `A` (abort). |
| `error_message_types` | Message types to write to the error log. This list must be a subset of `status_message_types`. |
| `status_number_patterns` | Regular expressions keyed by `task_name`, used to extract business numbers from status-bar parameters or message text. A named `number` capture group is used when present; otherwise the complete match is used. The captured number can later replace `input_placeholder`. |

For example, the `ME21N` pattern `(?<!\\d)(?P<number>\\d{10})(?!\\d)` extracts an isolated 10-digit number from a task's status-bar message. In JSON strings, each backslash must be escaped as a double backslash.

## Usage

Open PowerShell in the project root and install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

The dependency file currently lists `pywin32`, which provides the Windows COM integration used to connect to SAP GUI.

### Record a task

```powershell
python -m Main.record
```

Enter a task name when prompted, then perform the interactions to record in SAP GUI. The recorder tracks discovered SAP sessions; close the relevant connections when finished to end the recording. The task directory will contain:

- `timeline.jsonl`: the session lifecycle and SAP GUI operation timeline.
- `inputs.csv`: values extracted from recorded text operations, which can be parameterized for playback.

For example, task `T0001` is stored in `Recordings/T0001/`.

### Configure and run batch tasks

Edit `Template/RUN/Task_Run.csv` and add tasks using its CSV headers. For each row, `task_name` is the recorded task directory name and `parent_file_path` is its parent directory. For example, `T0001,Recordings` points to `Recordings/T0001/`.

Review the task's `inputs.csv`. Each row contains `GP` (input group), `connection`, `control_id`, and `text`. Provide the appropriate text values for each `GP`; the number of values must match the text-input events in the timeline.

Run playback:

```powershell
python -m Main.run
```

Tasks run in the order listed in the task table, using the values in each `GP` group. Validate recordings and task data in a non-production environment first.

## Directory overview

```text
Main/                   Recording and playback entry points
utils/                  SAP logon, configuration, recording, and runtime helpers
Template/RUN/            Batch task-table template
Recordings/              Recorded task data
.github/skills/           Copilot skills, including SAP API lookup
```

## Troubleshooting

- **SAP GUI or connection not found**: Confirm SAP GUI for Windows is installed and the configured connection name matches SAP Logon.
- **SAP GUI Scripting is unavailable**: Confirm Scripting is permitted in SAP GUI and on the SAP server, and check your account permissions.
- **Task files cannot be found**: Check `task_name`, `parent_file_path`, and the paths in the configuration.
- **Input count mismatch**: Make sure the number of text values in `inputs.csv` matches the text-input events in `timeline.jsonl`.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
