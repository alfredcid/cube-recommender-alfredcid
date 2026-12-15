from itertools import permutations

import pandas as pd
import streamlit as st

from score import MIN_SOURCES, feel_weights, rank_cubes, roc_weights

st.set_page_config(page_title="Speedcube Recommender", page_icon="🧊", layout="wide")


@st.cache_data
def load_data():
    cubes = pd.read_csv("data/cubes.csv")
    reviews = pd.read_csv("data/cube_reviews.csv")
    return cubes, reviews


cubes, reviews = load_data()

# ---------- Sidebar: the user's profile ----------
with st.sidebar:
    st.header("Your profile")
    avg = st.number_input("Current average of 12 (seconds)", 5.0, 120.0, 18.0, 0.5)
    goal = st.number_input("Goal average (seconds)", 3.0, 120.0, 15.0, 0.5)
    if goal >= avg:
        st.warning("Your goal isn't faster than your current average.")

    budget = st.slider("Max budget (USD)", 10, 100, 30)

    st.subheader("Required features")
    need_maglev = st.checkbox("MagLev", value=True)
    need_core = st.checkbox("Core magnets (auto-alignment)", value=True)

    st.subheader("What matters most?")
    options = ["value", "performance", "durability"]
    first = st.selectbox("Most important", options, index=0)
    second = st.selectbox("Second", [o for o in options if o != first], index=0)
    third = [o for o in options if o not in (first, second)][0]
    st.caption(f"Third: {third}")

must_have = []
if need_maglev:
    must_have.append("maglev")
if need_core:
    must_have.append("core_magnets")

profile = {
    "budget_max": float(budget),
    "must_have": must_have,
    "priorities": [first, second, third],
    "avg_seconds": avg,
    "goal_seconds": goal,
}

ranked, excluded = rank_cubes(profile, profile["priorities"], cubes, reviews)

# ---------- Main page ----------
st.title("🧊 Speedcube Recommender")
st.write(
    "Ranks 3x3 cubes using price, review evidence, and your own priorities. "
    "Set your profile in the sidebar."
)

if ranked.empty:
    st.warning(
        "No cubes match your filters. Try a higher budget or fewer required "
        "features, and see the exclusion reasons below."
    )
else:
    top = ranked.iloc[0]
    runner = ranked.iloc[1] if len(ranked) > 1 else None

    st.subheader(f"Best match: {top['name']}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Price", f"${top['price_usd']:.2f}")
    c2.metric("Overall score", f"{top['score']:.2f}")
    c3.metric("Performance", f"{top['performance']:.2f}")
    c4.metric("Value", f"{top['value']:.2f}")
    st.caption(
        f"Evidence: {int(top['n_sources'])} sources "
        f"({int(top['n_independent'])} independent) | "
        f"confidence: {top['confidence']} | price checked {top['price_date']}"
    )

    if top["confidence"] == "low":
        st.warning(
            "Confidence is low for this pick: its evidence is mostly retailer "
            "reviews, which tend to skew positive."
        )
    if runner is not None and top["score"] - runner["score"] < 0.02:
        st.info(
            f"{top['name']} and {runner['name']} are within 0.02 points, "
            "so treat them as a tie."
        )

    st.subheader("All ranked cubes")
    table = ranked[["name", "brand", "price_usd", "price_date", "performance",
                    "durability", "value", "score", "n_sources",
                    "n_independent", "confidence"]].copy()
    table.columns = ["Cube", "Brand", "Price ($)", "Price date", "Performance",
                     "Durability", "Value", "Score", "Sources", "Independent",
                     "Confidence"]
    st.dataframe(table.round(3), hide_index=True, use_container_width=True)
    st.bar_chart(ranked.set_index("name")["score"])

    # ---------- How the score was built ----------
    with st.expander("How your profile was turned into a score"):
        w = roc_weights(profile["priorities"])
        st.write("Priority weights:",
                 {k: round(v, 3) for k, v in w.items()})
        st.write("Performance blend:", feel_weights(profile))
        st.write(
            f"Cubes need at least {MIN_SOURCES} review sources to be ranked. "
            "Independent reviewers count double, and thin evidence is pulled "
            "toward a neutral 0.5."
        )

    # ---------- Sensitivity ----------
    st.subheader("Does your priority order change the winner?")
    rows = []
    for order in permutations(options):
        r, _ = rank_cubes(profile, list(order), cubes, reviews)
        rows.append({"Priority order": " > ".join(order),
                     "Top pick": r.iloc[0]["name"] if not r.empty else "-"})
    sens = pd.DataFrame(rows)
    st.dataframe(sens, hide_index=True, use_container_width=True)
    if sens["Top pick"].nunique() == 1:
        st.success("Same winner under every priority order, so this pick is robust.")
    else:
        st.info("The winner depends on how you order your priorities.")

# ---------- Transparency ----------
with st.expander("Cubes that were not ranked, and why"):
    if excluded:
        st.dataframe(pd.DataFrame(excluded, columns=["Cube", "Reason"]),
                     hide_index=True, use_container_width=True)
    else:
        st.write("Nothing was excluded.")

with st.expander("Data sources and limitations"):
    st.markdown(
        "- Prices come from one retailer (The Cubicle) on the dates shown and "
        "will change.\n"
        "- Review evidence is mostly retailer customer reviews, which skew "
        "positive. Independent reviews are weighted higher but are scarce and "
        "sometimes cover an earlier version of a cube.\n"
        "- Durability data is thin, so durability scores sit near neutral for "
        "most cubes.\n"
        "- Favorite-cuber preferences are not used in scoring yet. Pros are "
        "sponsored, and most of their cubes are above this budget range.\n"
        "- Scores are a transparent heuristic, not measured solve times."
    )
