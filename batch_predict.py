"""Step 3: batch prediction job.

connect -> read unpredicted rows -> load model -> predict -> write to predictions.
Idempotent: only rows without a prediction are processed.
"""
import logging
import sys
from datetime import datetime, timezone

import joblib
import pandas as pd

from db import BASE_DIR, FEATURES, MODEL_PATH, get_conn, init_db

LOG_FILE = BASE_DIR / "logs" / "batch.log"
LOG_FILE.parent.mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger("batch")

QUERY = f"""
SELECT i.id, {', '.join('i.' + f for f in FEATURES)}
FROM input_data i
LEFT JOIN predictions p ON p.id = i.id
WHERE p.id IS NULL
"""


def run() -> int:
    init_db()
    with get_conn() as conn:                                   # 1. connect
        df = pd.read_sql_query(QUERY, conn)                    # 2. read input
        if df.empty:
            log.info("No new rows to predict.")
            return 0

        model = joblib.load(MODEL_PATH)                        # 3. load model
        preds = model.predict(df[FEATURES])                    # 4. predict

        ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
        conn.executemany(                                      # 5. write results
            "INSERT INTO predictions (id, prediction, prediction_timestamp) VALUES (?, ?, ?)",
            [(int(i), str(p), ts) for i, p in zip(df["id"], preds)],
        )
    log.info("Wrote %d predictions.", len(df))
    return len(df)


if __name__ == "__main__":
    try:
        run()
    except Exception:
        log.exception("Batch job failed")
        sys.exit(1)
