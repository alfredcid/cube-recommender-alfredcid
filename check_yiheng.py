import sqlite3
import pandas as pd

conn = sqlite3.connect("data/cubes.db")
q = """
SELECT p.person_id, p.name, p.country_id,
       s.best_sec AS single_pb, s.world_rank AS single_rank,
       a.best_sec AS average_pb, a.world_rank AS average_rank
FROM wca_persons p
LEFT JOIN wca_pb_single s ON s.person_id = p.person_id
LEFT JOIN wca_pb_average a ON a.person_id = p.person_id
WHERE p.name LIKE '%Yiheng Wang%'
"""
print(pd.read_sql(q, conn).to_string())
conn.close()
