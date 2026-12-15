import sqlite3
import pandas as pd

DB = "data/cubes.db"

RATING = {"positive": 1.0, "mixed": 0.5, "negative": 0.0}
SOURCE_WEIGHT = {"independent_reviewer": 2.0, "retailer_customer": 1.0}
PRIOR_STRENGTH = 1.5   # how strongly sparse evidence is pulled toward neutral (0.5)
MIN_SOURCES = 2        # cubes with less evidence are not ranked
FEEL_ATTRS = ["corner_cutting", "speed_feel", "stability_autoalign"]
ALL_ATTRS = FEEL_ATTRS + ["durability"]

# Edit this to match you
PROFILE = {
    "budget_max": 30.0,
    "must_have": ["maglev", "core_magnets"],
    "priorities": ["value", "performance", "durability"],  # most important first
    "avg_seconds": 18.0,    # your current average of 12 (adjust)
    "goal_seconds": 15.0,   # where you want to get to (adjust)
}


def roc_weights(priorities):
    """Rank-order centroid weights: first priority counts most."""
    n = len(priorities)
    return {p: sum(1 / k for k in range(i + 1, n + 1)) / n
            for i, p in enumerate(priorities)}


def feel_weights(profile):
    """How performance is split, based on skill level and goal."""
    if profile["avg_seconds"] > 20:        # slower solvers: control matters most
        return {"corner_cutting": 0.3, "speed_feel": 0.2, "stability_autoalign": 0.5}
    if profile["goal_seconds"] < 10:       # chasing sub-10: speed matters more
        return {"corner_cutting": 0.4, "speed_feel": 0.4, "stability_autoalign": 0.2}
    return {"corner_cutting": 0.4, "speed_feel": 0.3, "stability_autoalign": 0.3}


def evidence_table(reviews):
    """Turn review labels into one 0-1 score per cube per attribute."""
    reviews = reviews.dropna(subset=["cube_id"]).copy()
    reviews["cube_id"] = reviews["cube_id"].astype(int)
    rows = []
    for cube_id, g in reviews.groupby("cube_id"):
        out = {"cube_id": cube_id,
               "n_sources": len(g),
               "n_independent": int((g["source_type"] == "independent_reviewer").sum())}
        w_all = g["source_type"].map(SOURCE_WEIGHT).fillna(1.0)
        for attr in ALL_ATTRS:
            vals = g[attr].map(RATING)          # 'unknown' -> NaN, ignored
            known = vals.notna()
            num = (vals[known] * w_all[known]).sum()
            den = w_all[known].sum()
            out[attr] = (num + PRIOR_STRENGTH * 0.5) / (den + PRIOR_STRENGTH)
        rows.append(out)
    return pd.DataFrame(rows)


def confidence(row):
    if row["n_independent"] >= 2 and row["n_sources"] >= 5:
        return "high"
    if row["n_independent"] >= 1 and row["n_sources"] >= 3:
        return "medium"
    return "low"


def rank_cubes(profile, priorities, cubes, reviews):
    df = cubes.merge(evidence_table(reviews), on="cube_id", how="left")

    eligible, excluded = [], []
    for _, row in df.iterrows():
        if pd.notna(row["price_usd"]) and row["price_usd"] > profile["budget_max"]:
            excluded.append((row["name"], "over budget"))
        elif any(row.get(f) != 1 for f in profile["must_have"]):
            excluded.append((row["name"], "missing a required feature (or not stated)"))
        elif pd.isna(row["n_sources"]) or row["n_sources"] < MIN_SOURCES:
            excluded.append((row["name"], "not enough review evidence"))
        else:
            eligible.append(row)

    if not eligible:
        return pd.DataFrame(), excluded

    ok = pd.DataFrame(eligible).copy()
    fw = feel_weights(profile)
    ok["performance"] = sum(ok[a] * w for a, w in fw.items())
    ok["perf_per_dollar"] = ok["performance"] / ok["price_usd"]
    ok["value"] = ok["perf_per_dollar"] / ok["perf_per_dollar"].max()

    w = roc_weights(priorities)
    ok["score"] = (w["value"] * ok["value"]
                   + w["performance"] * ok["performance"]
                   + w["durability"] * ok["durability"])
    ok["confidence"] = ok.apply(confidence, axis=1)
    ok = ok.sort_values("score", ascending=False)
    return ok, excluded


if __name__ == "__main__":
    conn = sqlite3.connect(DB)
    cubes = pd.read_sql("SELECT * FROM cubes", conn)
    reviews = pd.read_sql("SELECT * FROM cube_reviews", conn)
    conn.close()

    show = ["name", "price_usd", "performance", "durability", "value",
            "score", "n_sources", "n_independent", "confidence"]

    w = roc_weights(PROFILE["priorities"])
    print("Priority weights:", {k: round(v, 3) for k, v in w.items()})
    print("Performance blend:", feel_weights(PROFILE))

    ranked, excluded = rank_cubes(PROFILE, PROFILE["priorities"], cubes, reviews)
    print("\n=== RANKING ===")
    print(ranked[show].round(3).to_string(index=False))

    print("\n=== NOT RANKED ===")
    for name, why in excluded:
        print(f"  {name}: {why}")

    print("\n=== SENSITIVITY: does the winner change with your priorities? ===")
    scenarios = {
        "value > performance > durability": ["value", "performance", "durability"],
        "performance > value > durability": ["performance", "value", "durability"],
        "durability > performance > value": ["durability", "performance", "value"],
    }
    for label, order in scenarios.items():
        r, _ = rank_cubes(PROFILE, order, cubes, reviews)
        names = " > ".join(f"{n} ({s:.2f})" for n, s in zip(r["name"], r["score"]))
        print(f"{label}:\n  {names}")
