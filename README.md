# No WhatsApp Focus Blocker

A small Windows-only focus blocker that force-closes WhatsApp during a timed focus session.

## How it works (brief)

This project runs as a 3-part system:

1. Launcher (`focus_launcher.py`)
   - Shows the terminal menu.
   - Starts a session for a chosen duration.
   - Writes session state files.
   - Starts both background workers.

2. Enforcer (`focus_a.py`, built as `whack.exe`)
   - Detects active focus session.
   - Kills WhatsApp process repeatedly while the session is active.
   - Handles delayed early-stop logic.

3. Guard (`focus_b.py`, built as `mole.exe`)
   - Monitors the enforcer.
   - Restarts it if it stops.

State is stored under:

- `%LOCALAPPDATA%\Microsoft\CLR_v4.0_32\UsageLogs\session.txt`
- `%LOCALAPPDATA%\Microsoft\CLR_v4.0_32\UsageLogs\stop_requested.txt`

## Requirements

- Windows
- Python 3.9+ (recommended)
- pip

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run directly from Python

For development/testing, open 3 terminals in the project folder and run:

Terminal 1:

```bash
python focus_b.py
```

Terminal 2:

```bash
python focus_a.py
```

Terminal 3:

```bash
python focus_launcher.py
```

Note: The launcher is coded to start `whack.exe` and `mole.exe`. If you run only `.py` files, start all three scripts manually as shown above.

## Build standalone executables

Use the included batch file:

```bat
build_blocker.bat
```

This builds:

- `dist\whack.exe`
- `dist\mole.exe`
- `dist\focus_launcher.exe`

Run `focus_launcher.exe` from the same folder where `whack.exe` and `mole.exe` exist.

## Major configurable parameters

You can tune behavior without changing core logic.

### In `focus_launcher.py`

- `STOP_DELAY_MINUTES = 5`
  - Cooldown after user requests early stop.
- `DATA_DIR = ...UsageLogs`
  - Location for session state files.
- `SCRIPT_A = BASE / "whack.exe"`
- `SCRIPT_B = BASE / "mole.exe"`
  - Executable names/paths expected by launcher.
- Menu focus presets (25/45/60/90)
  - Change preset durations in the menu section.

### In `focus_a.py`

- `STOP_DELAY_MINUTES = 1`
  - Enforcer-side unlock delay check (keep aligned with launcher for predictable behavior).
- `KILL_INTERVAL_SECONDS = 0.5`
  - How frequently WhatsApp is checked and killed.
- `DATA_DIR = ...UsageLogs`
  - Must match the same data folder used by launcher.

### In `focus_b.py`

- `CHECK_INTERVAL_SECONDS = 0.1`
  - How often guard checks whether enforcer is alive.
- `DATA_DIR = ...UsageLogs`
  - Must match the same data folder used by launcher/enforcer.

## Tips

- Keep the same `DATA_DIR` in all scripts.
- Keep `STOP_DELAY_MINUTES` consistent between launcher and enforcer.
- Lower intervals increase strictness but also increase CPU usage.

## Troubleshooting

- If nothing happens, verify WhatsApp process name contains `whatsapp` in Task Manager.
- If launcher cannot start workers, ensure `whack.exe` and `mole.exe` are in the same directory as `focus_launcher.exe`.
- If build fails, reinstall dependencies and make sure `pyinstaller` is available.
