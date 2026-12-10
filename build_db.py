import sqlite3
import pandas as pd

conn = sqlite3.connect("data/cubes.db")

cubes = pd.read_csv("data/cubes.csv")
cubes.to_sql("cubes", conn, if_exists="replace", index=False)

print(f"Loaded {len(cubes)} cubes into data/cubes.db")
conn.close()
