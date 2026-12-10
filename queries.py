import sqlite3
import pandas as pd

conn = sqlite3.connect("data/cubes.db")

# Query 1: cubes with maglev, cheapest first
q1 = """
SELECT name, brand, price_usd
FROM cubes
WHERE maglev = 1
ORDER BY price_usd
"""
print("Maglev cubes:")
print(pd.read_sql(q1, conn))

# Query 2: average price by brand
q2 = """
SELECT brand, COUNT(*) AS num_cubes, ROUND(AVG(price_usd), 2) AS avg_price
FROM cubes
GROUP BY brand
"""
print("\nBy brand:")
print(pd.read_sql(q2, conn))

# Query 3: cubes with core magnets (auto-alignment) under $35
q3 = """
SELECT name, price_usd
FROM cubes
WHERE core_magnets = 1 AND price_usd <= 35
"""
print("\nCore magnets under $35:")
print(pd.read_sql(q3, conn))

conn.close()
