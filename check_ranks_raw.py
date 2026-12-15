import pandas as pd

r = pd.read_csv("data/raw/WCA_export_ranks_single.tsv", sep="\t")
print("Total rows:", len(r))
print("\nRows per event (top 5):")
print(r["event_id"].value_counts().head())

r333 = r[r["event_id"] == "333"]
print("\n3x3 rows:", len(r333))
print("Best world_rank present:", r333["world_rank"].min())
print("Worst world_rank present:", r333["world_rank"].max())
print("\nFastest 3x3 rows in the file:")
print(r333.sort_values("best").head())
