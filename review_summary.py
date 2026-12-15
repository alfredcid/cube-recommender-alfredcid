import sqlite3
import pandas as pd

conn = sqlite3.connect("data/cubes.db")
q = """
SELECT c.name, c.price_usd, r.source_type,
       COUNT(*) AS num_sources,
       SUM(r.corner_cutting = 'positive') AS cc_positive,
       SUM(r.corner_cutting = 'negative') AS cc_negative
FROM cube_reviews r
JOIN cubes c ON c.cube_id = r.cube_id
GROUP BY c.name, c.price_usd, r.source_type
ORDER BY c.price_usd
"""
print(pd.read_sql(q, conn).to_string())
conn.close()
