import sqlite3
import pandas as pd

conn = sqlite3.connect("data/cubes.db")

print("Fastest single, straight from results:")
print(pd.read_sql("""
    SELECT person_name, person_id, best_sec, competition_id
    FROM wca_results_333
    WHERE best_sec IS NOT NULL
    ORDER BY best_sec ASC
    LIMIT 5
""", conn))

print("\nFastest average, straight from results:")
print(pd.read_sql("""
    SELECT person_name, person_id, average_sec, competition_id
    FROM wca_results_333
    WHERE average_sec IS NOT NULL AND format_id = 'a'
    ORDER BY average_sec ASC
    LIMIT 5
""", conn))

conn.close()
