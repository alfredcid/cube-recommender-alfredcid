import sqlite3
import pandas as pd

conn = sqlite3.connect("data/cubes.db")
q = """
SELECT cc.cuber_name, cc.cube_name, cc.evidence_type,
       s.best_sec AS current_single_pb, a.best_sec AS current_average_pb
FROM cuber_cubes cc
LEFT JOIN wca_pb_single s ON s.person_id = cc.person_id
LEFT JOIN wca_pb_average a ON a.person_id = cc.person_id
"""
print(pd.read_sql(q, conn).to_string())
conn.close()
