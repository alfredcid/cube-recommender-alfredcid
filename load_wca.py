import sqlite3
import pandas as pd

RAW = "data/raw/"
# Read everything as text so pandas can't guess types differently per chunk
READ = dict(sep="\t", keep_default_na=False, na_values=[""], dtype=str)

conn = sqlite3.connect("data/cubes.db")


def to_seconds(series):
    """Centiseconds (text) -> seconds rounded to hundredths.
    DNF, DNS and empty results (values <= 0) become NaN."""
    nums = pd.to_numeric(series, errors="coerce")
    return nums.where(nums > 0).div(100).round(2)


# 1) 3x3 results, read in chunks because the file is large
cols = ["id", "best", "average", "competition_id", "round_type_id", "event_id",
        "person_name", "person_id", "format_id", "person_country_id"]
total = 0
first = True
for chunk in pd.read_csv(RAW + "WCA_export_results.tsv",
                         usecols=cols, chunksize=500_000, **READ):
    chunk = chunk[chunk["event_id"] == "333"].copy()
    chunk["best_sec"] = to_seconds(chunk["best"])
    chunk["average_sec"] = to_seconds(chunk["average"])
    chunk = chunk.drop(columns=["best", "average", "event_id"])
    chunk.to_sql("wca_results_333", conn,
                 if_exists="replace" if first else "append", index=False)
    first = False
    total += len(chunk)
    print(f"  ...{total:,} 3x3 results loaded")

# 2) People: keep only the current record for each competitor
persons = pd.read_csv(RAW + "WCA_export_persons.tsv", **READ)
persons = persons[persons["sub_id"] == "1"][["wca_id", "name", "country_id"]]
persons = persons.rename(columns={"wca_id": "person_id"})
persons.to_sql("wca_persons", conn, if_exists="replace", index=False)

# 3) Competitions (skip cancelled ones)
comps = pd.read_csv(
    RAW + "WCA_export_competitions.tsv",
    usecols=["id", "name", "country_id", "year", "month", "day", "cancelled"],
    **READ)
comps = comps[comps["cancelled"] == "0"].drop(columns="cancelled")
for c in ("year", "month", "day"):
    comps[c] = pd.to_numeric(comps[c], errors="coerce")
comps = comps.rename(columns={"id": "competition_id", "name": "competition_name"})
comps.to_sql("wca_competitions", conn, if_exists="replace", index=False)

# 4) Current personal bests for 3x3 (single and average)
for kind in ("single", "average"):
    ranks = pd.read_csv(RAW + f"WCA_export_ranks_{kind}.tsv", **READ)
    ranks = ranks[ranks["event_id"] == "333"].copy()
    ranks["best_sec"] = to_seconds(ranks["best"])
    for c in ("world_rank", "continent_rank", "country_rank"):
        ranks[c] = pd.to_numeric(ranks[c], errors="coerce")
    ranks = ranks.drop(columns=["best", "event_id"])
    ranks.to_sql(f"wca_pb_{kind}", conn, if_exists="replace", index=False)

# 5) Indexes make joins and lookups fast
cur = conn.cursor()
cur.execute("CREATE INDEX IF NOT EXISTS idx_res_person ON wca_results_333(person_id)")
cur.execute("CREATE INDEX IF NOT EXISTS idx_res_comp ON wca_results_333(competition_id)")
conn.commit()

# 6) Sanity check: row counts and the current top 5 for each PB type
print("\nRow counts:")
for t in ("wca_results_333", "wca_persons", "wca_competitions",
          "wca_pb_single", "wca_pb_average"):
    n = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(f"  {t}: {n:,}")

for kind in ("single", "average"):
    q = f"""
    SELECT p.name, r.best_sec, r.world_rank
    FROM wca_pb_{kind} r
    JOIN wca_persons p ON p.person_id = r.person_id
    WHERE r.best_sec IS NOT NULL
    ORDER BY r.best_sec
    LIMIT 5
    """
    print(f"\nTop 5 3x3 {kind}:")
    print(pd.read_sql(q, conn))

conn.close()
