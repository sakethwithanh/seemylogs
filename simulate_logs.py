"""Simulate a live app writing logs. Appends to logs/live_demo.log forever.

Run:  python simulate_logs.py
Then in the UI: click live_demo.log, tick "Live".  Ctrl+C to stop.
"""
import logging
import random
import time
from pathlib import Path

LOG_PATH = Path(__file__).parent / "logs" / "live_demo.log"
LOG_PATH.parent.mkdir(exist_ok=True)

logger = logging.getLogger("SimApp")
logger.setLevel(logging.DEBUG)
handler = logging.FileHandler(LOG_PATH, mode="w", encoding="utf-8")
handler.setFormatter(
    logging.Formatter("%(asctime)s | %(levelname)-8s | %(name)-12s | %(message)s")
)
logger.addHandler(handler)

STEPS = [
    (logging.INFO, "request received id=%d"),
    (logging.DEBUG, "cache lookup id=%d"),
    (logging.INFO, "db query took %dms"),
    (logging.WARNING, "slow response id=%d"),
    (logging.INFO, "response sent id=%d"),
]

print(f"Writing to {LOG_PATH}\nCtrl+C to stop.")
i = 0
try:
    while True:
        i += 1
        lvl, msg = random.choice(STEPS)
        logger.log(lvl, msg % random.randint(1, 999))
        # occasional error with traceback
        if random.random() < 0.06:
            try:
                1 / 0
            except ZeroDivisionError:
                logger.error("processing failed id=%d", i, exc_info=True)
        time.sleep(random.uniform(0.3, 1.2))
except KeyboardInterrupt:
    print(f"\nStopped after {i} entries.")
