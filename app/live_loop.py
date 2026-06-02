import subprocess
import sys
import time
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent
MAIN_LIVE_PATH = BASE_DIR / "main_live.py"

SLEEP_SECONDS = 10


def run_main_live_once():
    print("\n" + "=" * 60)
    print(f"LIVE LOOP TICK: {datetime.now()}")
    print("=" * 60)

    result = subprocess.run(
        [sys.executable, str(MAIN_LIVE_PATH)],
        text=True
    )

    print(f"main_live.py finished with code: {result.returncode}")


def main():
    print("LIVE LOOP STARTED")
    print(f"Running: {MAIN_LIVE_PATH}")
    print(f"Interval: {SLEEP_SECONDS} seconds")
    print("Press CTRL+C to stop")

    while True:
        try:
            run_main_live_once()
            time.sleep(SLEEP_SECONDS)

        except KeyboardInterrupt:
            print("\nLIVE LOOP STOPPED BY USER")
            break

        except Exception as e:
            print(f"LOOP ERROR: {e}")
            time.sleep(SLEEP_SECONDS)


if __name__ == "__main__":
    main()