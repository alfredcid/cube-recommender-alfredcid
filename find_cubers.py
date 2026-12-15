import sqlite3
import pandas as pd

conn = sqlite3.connect("data/cubes.db")
names = ["Max Park", "Yiheng Wang", "Xuanyi Geng", "Teodor Zajder",
         "Tymon Kolasi", "Yang Pin Xiu"]

for n in names:
    q = """
    SELECT p.person_id, p.name, s.best_sec AS single_pb, a.best_sec AS average_pb
    FROM wca_persons p
    LEFT JOIN wca_pb_single s ON s.person_id = p.person_id
    LEFT JOIN wca_pb_average a ON a.person_id = p.person_id
    WHERE p.name LIKE ?
    """
    print(pd.read_sql(q, conn, params=(f"%{n}%",)), "\n")

conn.close()
