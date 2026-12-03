"""Quick check of what's in the DB."""
from db import get_conn

with get_conn() as c:
    print("input_data rows :", c.execute("SELECT COUNT(*) FROM input_data").fetchone()[0])
    print("predictions rows:", c.execute("SELECT COUNT(*) FROM predictions").fetchone()[0])
    print("\nLatest predictions:")
    for r in c.execute("""SELECT p.id, i.sepal_length, i.sepal_width, i.petal_length, i.petal_width,
                                 p.prediction, p.prediction_timestamp
                          FROM predictions p JOIN input_data i USING(id)
                          ORDER BY p.prediction_timestamp DESC, p.id DESC LIMIT 10"""):
        print(r)
