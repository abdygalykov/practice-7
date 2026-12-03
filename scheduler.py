"""Step 4 (option A): Python scheduler. Runs the batch job every N minutes.

  python scheduler.py                 # every 5 min
  python scheduler.py --minutes 1     # for quick demo
  python scheduler.py --simulate      # also inserts 5 new rows before every run
"""
import argparse
import logging

from apscheduler.schedulers.blocking import BlockingScheduler

from batch_predict import run
from seed_data import add_new_rows

log = logging.getLogger("scheduler")


def job(simulate: bool) -> None:
    if simulate:
        add_new_rows(5)
    run()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutes", type=int, default=5)
    ap.add_argument("--simulate", action="store_true")
    args = ap.parse_args()

    sched = BlockingScheduler()
    sched.add_job(job, "interval", minutes=args.minutes, args=[args.simulate],
                  next_run_time=__import__("datetime").datetime.now())  # run immediately
    log.warning("Scheduler started: every %d min. Ctrl+C to stop.", args.minutes)
    try:
        sched.start()
    except (KeyboardInterrupt, SystemExit):
        pass
