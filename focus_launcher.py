import os
import sys
import time
import psutil
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

DATA_DIR = Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "CLR_v4.0_32" / "UsageLogs"
DATA_DIR.mkdir(parents=True, exist_ok=True)  # Ensure the folder exists

SESSIONFILE = DATA_DIR / "session.txt"
STOPFILE = DATA_DIR / "stop_requested.txt"
STOP_DELAY_MINUTES = 5

# A and B sit in the same folder as the launcher
BASE = Path(sys.executable).parent
SCRIPT_A = BASE / "whack.exe"
SCRIPT_B = BASE / "mole.exe"


def clear():
    os.system("cls")


def banner():
    print()
    print("  ==========================================")
    print("   FOCUS BLOCKER")
    print("  ==========================================")
    print()


def is_running(name: str) -> bool:
    for proc in psutil.process_iter(["name"]):
        try:
            if proc.info["name"] and name in proc.info["name"].lower():
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return False


def launch_pair():
    """Start A and B as hidden background processes."""
    subprocess.Popen(
        [str(SCRIPT_B)], creationflags=subprocess.CREATE_NO_WINDOW)
    time.sleep(0.5)
    subprocess.Popen(
        [str(SCRIPT_A)], creationflags=subprocess.CREATE_NO_WINDOW)


def is_session_active() -> bool:
    if not SESSIONFILE.exists():
        return False
    try:
        end_time = datetime.fromisoformat(SESSIONFILE.read_text().strip())
        return datetime.now() < end_time
    except Exception:
        return False


def get_session_end():
    try:
        return datetime.fromisoformat(SESSIONFILE.read_text().strip())
    except Exception:
        return None


def start_session(mins: int):
    end_time = datetime.now() + timedelta(minutes=mins)
    SESSIONFILE.write_text(end_time.isoformat())
    STOPFILE.unlink(missing_ok=True)

    # Launch A and B if not already running
    if not is_running("whack") or not is_running("mole"):
        launch_pair()

    print(f"\n  Session started! Blocking WhatsApp for {mins} minute(s).")
    print(f"  Ends at: {end_time.strftime('%H:%M:%S')}")
    print()


def request_stop():
    if not is_session_active():
        print("\n  No active session.")
        return

    if STOPFILE.exists():
        try:
            requested_at = datetime.fromisoformat(STOPFILE.read_text().strip())
            unlock_at = requested_at + timedelta(minutes=STOP_DELAY_MINUTES)
            remaining = max(
                1, int((unlock_at - datetime.now()).total_seconds() // 60) + 1)
            print(
                f"\n  Stop already requested. ~{remaining} minute(s) until unlock.")
        except Exception:
            print("\n  Stop already requested.")
    else:
        STOPFILE.write_text(datetime.now().isoformat())
        print(
            f"\n  Stop requested. WhatsApp unblocks in {STOP_DELAY_MINUTES} minutes.")
        print("  Block continues until then — no way to skip it.")


def show_status():
    banner()
    if is_session_active():
        end = get_session_end()
        remaining = max(
            1, int((end - datetime.now()).total_seconds() // 60) + 1)
        print(f"  Status:          BLOCKING")
        print(f"  Ends at:         {end.strftime('%H:%M:%S')}")
        print(f"  Time remaining:  ~{remaining} minute(s)")
        if STOPFILE.exists():
            try:
                req = datetime.fromisoformat(STOPFILE.read_text().strip())
                unlock = req + timedelta(minutes=STOP_DELAY_MINUTES)
                rem_stop = max(
                    1, int((unlock - datetime.now()).total_seconds() // 60) + 1)
                print(f"  Early stop:      unlocks in ~{rem_stop} minute(s)")
            except Exception:
                pass
    else:
        print("  Status:  IDLE — no active session")
    print()


def menu():
    while True:
        clear()
        banner()

        # Status line
        if is_session_active():
            end = get_session_end()
            remaining = max(
                1, int((end - datetime.now()).total_seconds() // 60) + 1)
            print(
                f"  Status: BLOCKING  |  ~{remaining} min left  |  ends {end.strftime('%H:%M:%S')}")
            if STOPFILE.exists():
                try:
                    req = datetime.fromisoformat(STOPFILE.read_text().strip())
                    unlock = req + timedelta(minutes=STOP_DELAY_MINUTES)
                    rem_stop = max(
                        1, int((unlock - datetime.now()).total_seconds() // 60) + 1)
                    print(
                        f"  Early stop requested — unlocks in ~{rem_stop} minute(s)")
                except Exception:
                    pass
        else:
            print("  Status: IDLE  |  No active session")

        print()
        print("  ----------------------------------------")
        print()

        if is_session_active():
            print("  [1]  Request early stop  (5 min cooldown)")
            print("  [2]  Status")
            print("  [3]  Exit")
            print()
            choice = input("  Your choice: ").strip()

            if choice == "1":
                clear()
                banner()
                request_stop()
                input("\n  Press Enter to continue.")
            elif choice == "2":
                clear()
                show_status()
                input("  Press Enter to continue.")
            elif choice == "3":
                break

        else:
            print("  [1]  Focus  25 minutes")
            print("  [2]  Focus  45 minutes")
            print("  [3]  Focus  60 minutes")
            print("  [4]  Focus  90 minutes")
            print("  [5]  Custom duration")
            print("  [6]  Exit")
            print()
            choice = input("  Your choice: ").strip()

            mins = None
            if choice == "1":
                mins = 25
            elif choice == "2":
                mins = 45
            elif choice == "3":
                mins = 60
            elif choice == "4":
                mins = 90
            elif choice == "5":
                clear()
                banner()
                try:
                    raw = input("  Enter duration in minutes: ").strip()
                    mins = int(raw)
                    if mins <= 0:
                        raise ValueError
                except ValueError:
                    print("\n  Invalid input.")
                    time.sleep(1.5)
                    continue
            elif choice == "6":
                break
            else:
                continue

            if mins:
                clear()
                banner()
                start_session(mins)
                input("  Press Enter to continue.")


if __name__ == "__main__":
    menu()
