import pandas as pd
import requests

cubes = pd.read_csv("data/cubes.csv")
reviews = pd.read_csv("data/cube_reviews.csv")
urls = pd.concat([cubes["source_url"], reviews["source_url"]]).dropna().unique()

for u in urls:
    try:
        r = requests.get(u, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        print(r.status_code, u)
    except Exception as e:
        print("ERR", u, type(e).__name__)
