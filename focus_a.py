import os
import sys
import time
import psutil
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

# Change these lines (roughly lines 10-11)
DATA_DIR = Path(os.environ["LOCALAPPDATA"]) / \
    "Microsoft" / "CLR_v4.0_32" / "UsageLogs"
DATA_DIR.mkdir(parents=True, exist_ok=True)
SESSIONFILE = DATA_DIR / "session.txt"
STOPFILE = DATA_DIR / "stop_requested.txt"
SCRIPT_B = Path(sys.executable).parent / "mole.exe"

STOP_DELAY_MINUTES = 1
KILL_INTERVAL_SECONDS = 0.5


def kill_whatsapp():
    for proc in psutil.process_iter(["name"]):
        try:
            if proc.info["name"] and "whatsapp" in proc.info["name"].lower():
                proc.kill()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass


def is_b_running() -> bool:
    for proc in psutil.process_iter(["name"]):
        try:
            if proc.info["name"] and "mole" in proc.info["name"].lower():
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return False


def start_b():
    if SCRIPT_B.exists():
        subprocess.Popen(
            [str(SCRIPT_B)],
            creationflags=subprocess.CREATE_NO_WINDOW
        )


def is_session_active() -> bool:
    if not SESSIONFILE.exists():
        return False
    try:
        end_time = datetime.fromisoformat(SESSIONFILE.read_text().strip())
        return datetime.now() < end_time
    except Exception:
        return False


def check_early_stop() -> bool:
    if not STOPFILE.exists():
        return False
    try:
        requested_at = datetime.fromisoformat(STOPFILE.read_text().strip())
        unlock_at = requested_at + timedelta(minutes=STOP_DELAY_MINUTES)
        return datetime.now() >= unlock_at
    except Exception:
        return False


def clear_session():
    SESSIONFILE.unlink(missing_ok=True)
    STOPFILE.unlink(missing_ok=True)


def main():
    # Make sure B is running when A starts
    if not is_b_running():
        start_b()

    while True:
        # Keep B alive — if it died, restart it
        if not is_b_running():
            start_b()

        if is_session_active():
            if check_early_stop():
                clear_session()
            else:
                kill_whatsapp()
        else:
            # Session ended naturally — clean up
            if SESSIONFILE.exists():
                clear_session()

        time.sleep(KILL_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
