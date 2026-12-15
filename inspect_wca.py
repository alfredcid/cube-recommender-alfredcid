import pathlib
import pandas as pd

for f in sorted(pathlib.Path("data/raw").glob("*.tsv")):
    cols = pd.read_csv(f, sep="\t", nrows=0).columns.tolist()
    print(f.name)
    print("  ", cols, "\n")
