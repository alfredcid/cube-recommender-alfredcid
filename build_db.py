import sqlite3
import pandas as pd

conn = sqlite3.connect("data/cubes.db")

for table, path in (("cubes", "data/cubes.csv"),
                    ("cuber_cubes", "data/cuber_cubes.csv"),
                    ("cube_reviews", "data/cube_reviews.csv")):
    df = pd.read_csv(path)
    df.to_sql(table, conn, if_exists="replace", index=False)
    print(f"Loaded {len(df)} rows into {table}")

conn.close()
