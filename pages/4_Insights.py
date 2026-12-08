"""
Page: charts about the flat's tastes and the recipes – OWNER: Person 4

Covers graded requirement 3 (visualisation that serves the use case).

--- AI-generated (Claude, 23.11.2026): page outline only; prompt: "skeleton
for a flat-share recipe recommender in Streamlit". Charts written by the team. ---
"""

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.db import get_flatmates, get_ratings, get_recipes, init_db
from utils.preferences import cuisine_votes

init_db()
st.title("📊 Insights")

flatmates = get_flatmates()
recipes = get_recipes()
ratings = get_ratings()

st.write(f"{len(flatmates)} flatmates · {len(recipes)} cached recipes · {len(ratings)} ratings")

if not flatmates:
    st.info("Add flatmates first (page 'Flatmates') or run seed_demo.py.")
    st.stop()

# Chart 1: which cuisines do most flatmates like? ----------------------------
st.subheader("Where do our tastes overlap?")
votes = cuisine_votes(flatmates)
if votes:
    votes_table = pd.DataFrame({"Cuisine": list(votes.keys()),
                                "Flatmates": list(votes.values())})
    votes_table = votes_table.sort_values("Flatmates", ascending=False)
    fig = px.bar(votes_table, x="Cuisine", y="Flatmates",
                 title="Number of flatmates who like each cuisine")
    st.plotly_chart(fig, width="stretch")
else:
    st.info("Nobody has picked favourite cuisines yet.")

# Chart 2: what restricts the flat the most? ---------------------------------
st.subheader("What restricts our cooking the most?")
restrictions = {}
for mate in flatmates:
    items = list(mate["intolerances"])
    if mate["diet"] != "None":
        items.append(mate["diet"])
    for item in items:
        restrictions[item] = restrictions.get(item, 0) + 1

if restrictions:
    restr_table = pd.DataFrame({"Restriction": list(restrictions.keys()),
                                "Flatmates": list(restrictions.values())})
    fig = px.bar(restr_table, x="Flatmates", y="Restriction", orientation="h",
                 title="Diets and intolerances in the flat")
    st.plotly_chart(fig, width="stretch")
else:
    st.info("No diets or intolerances – you can cook anything!")

# Chart 3: who liked which recipe? ---------------------------------------------
st.subheader("Who liked which recipe?")
if ratings:
    id_to_name = {mate["id"]: mate["name"] for mate in flatmates}
    rows = []
    for rating in ratings:
        rows.append({"Flatmate": id_to_name.get(rating["flatmate_id"], "?"),
                     "Recipe": rating["title"],
                     "Liked": rating["liked"]})
    matrix = pd.DataFrame(rows).pivot_table(index="Flatmate", columns="Recipe",
                                            values="Liked")
    fig = px.imshow(matrix, color_continuous_scale=["#d9534f", "#5cb85c"],
                    zmin=0, zmax=1, title="1 = 👍, 0 = 👎, empty = not rated")
    st.plotly_chart(fig, width="stretch")
else:
    st.info("No ratings yet – rate some recipes on the page 'Rate recipes'.")