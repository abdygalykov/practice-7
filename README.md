# Batch Prediction Pipeline (Practical Task 7)

A simulated production ML batch system: **DB -> model -> predictions back to DB -> on a schedule**.

- Dataset: Iris (bundled with scikit-learn), model: RandomForestClassifier
- Database: SQLite (`data/batch.db`), tables `input_data` and `predictions`
- Scheduling: APScheduler (`scheduler.py`) or cron (`crontab.example`)

## Structure
| File | Purpose |
|---|---|
| `db.py` | DB connection, schema (`input_data`, `predictions`) |
| `train_model.py` | trains and saves `models/model.joblib` |
| `seed_data.py` | fills `input_data` / simulates new incoming rows |
| `batch_predict.py` | the batch job (read -> predict -> write) |
| `scheduler.py` | runs the job every N minutes |
| `show_results.py` | prints DB contents |
| `crontab.example` | cron alternative |

## Schema
```
input_data(id PK, sepal_length, sepal_width, petal_length, petal_width)
predictions(id PK -> input_data.id, prediction, prediction_timestamp)
```

## Run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python train_model.py        # train + save model
python seed_data.py          # create tables, load 150 rows
python batch_predict.py      # one manual batch run
python show_results.py       # inspect results
```

## Scheduling
**Python scheduler** (every 5 min; `--simulate` adds 5 new rows before each run to show new data being picked up):
```bash
python scheduler.py --minutes 5 --simulate
```
**Cron** (edit the absolute paths first):
```bash
crontab crontab.example      # installs: */5 * * * * ... batch_predict.py
crontab -l                   # verify
tail -f logs/cron.log
```

## Design notes
- Idempotent: only rows without a prediction (LEFT JOIN ... IS NULL) are processed, so reruns never duplicate.
- All writes in one transaction; failures are logged to `logs/batch.log` and exit non-zero.
- Absolute paths via `pathlib`, so it works under cron.
