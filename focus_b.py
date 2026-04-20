import os
import sys
import time
import psutil
import subprocess
from pathlib import Path

# Change this line (roughly line 8)
DATA_DIR = Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "CLR_v4.0_32" / "UsageLogs"
SESSIONFILE = DATA_DIR / "session.txt"

SCRIPT_A = Path(sys.executable).parent / "whack.exe"
CHECK_INTERVAL_SECONDS = 0.1


def is_a_running() -> bool:
    for proc in psutil.process_iter(["name"]):
        try:
            if proc.info["name"] and "whack" in proc.info["name"].lower():
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return False


def start_a():
    if SCRIPT_A.exists():
        subprocess.Popen(
            [str(SCRIPT_A)],
            creationflags=subprocess.CREATE_NO_WINDOW
        )


def main():
    while True:
        if not is_a_running():
            start_a()
        time.sleep(CHECK_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
