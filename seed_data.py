"""Step 2: create tables and fill input_data.

  python seed_data.py            -> initial load (150 rows, only if table empty)
  python seed_data.py --new 5    -> simulate 5 NEW rows arriving (used by scheduler/demo)
"""
import argparse
import random

from sklearn.datasets import load_iris

from db import FEATURES, get_conn, init_db

INSERT = f"INSERT INTO input_data ({', '.join(FEATURES)}) VALUES (?, ?, ?, ?)"


def seed_initial() -> None:
    with get_conn() as conn:
        count = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
        if count:
            print(f"input_data already has {count} rows, skipping.")
            return
        df = load_iris(as_frame=True).data
        conn.executemany(INSERT, df.values.tolist())
        print(f"Inserted {len(df)} rows into input_data.")


def add_new_rows(n: int) -> None:
    """Simulate fresh data: jitter random existing rows."""
    with get_conn() as conn:
        rows = conn.execute(
            f"SELECT {', '.join(FEATURES)} FROM input_data ORDER BY RANDOM() LIMIT ?", (n,)
        ).fetchall()
        new = [[round(v + random.uniform(-0.2, 0.2), 1) for v in r] for r in rows]
        conn.executemany(INSERT, new)
        print(f"Inserted {len(new)} new rows.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--new", type=int, default=0)
    args = ap.parse_args()
    init_db()
    add_new_rows(args.new) if args.new else seed_initial()
