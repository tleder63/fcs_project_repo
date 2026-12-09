"""
Page: charts about the flat's tastes and the recipes – OWNER: Person 4

Covers graded requirement 3 (visualisation that serves the use case).
Uses pandas groupby() / mean() / sort_values() as in the Data Science lecture (week 8).

--- AI-generated (Claude, 23.11.2026): page outline only; prompt: "skeleton
for a flat-share recipe recommender in Streamlit". Charts drafted with Claude
(08.12.2026), reviewed by the team. ---
"""

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.db import get_flatmates, get_ratings, get_recipes, init_db

st.set_page_config(page_title="Insights · FlatFood", page_icon="📊", layout="wide")
init_db()
st.title("📊 Insights")
st.caption("How the flat's tastes compare – based on everyone's ratings.")

flatmates = get_flatmates()
recipes = get_recipes()
ratings = get_ratings()

if not flatmates or not ratings:
    st.info("No data yet – add flatmates and rate some recipes first.")
    st.stop()

# Link for every recipe title. Demo recipes have no URL -> fall back to a web search.
def recipe_link(title):
    for r in recipes:
        if r["title"] == title and r.get("source_url"):
            return r["source_url"]
    return "https://www.google.com/search?q=" + title.replace(" ", "+") + "+recipe"


def lock(fig):
    """Make a chart read-only: no zooming, no dragging, no toolbar."""
    fig.update_layout(dragmode=False)
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


NO_TOOLBAR = {"displayModeBar": False}


def show_clicked_recipe(event):
    """If a bar/point was clicked, show a button that opens that recipe."""
    points = event.selection.points if event else []
    if points:
        title = points[0]["customdata"][0]
        st.link_button(f"🔗 Open recipe: {title}", recipe_link(title))


# One table with one row per rating – the basis for all charts below. -----------
id_to_name = {mate["id"]: mate["name"] for mate in flatmates}
rows = []
for rating in ratings:
    rows.append({
        "Flatmate": id_to_name.get(rating["flatmate_id"], "?"),
        "Recipe": rating["title"],
        "Cuisine": rating["cuisines"][0] if rating["cuisines"] else "Other",
        "Liked": rating["liked"] * 100,          # 1 -> 100 %, 0 -> 0 %
    })
df = pd.DataFrame(rows)

# Same idea per cuisine for the whole flat (needed for G and B)
cuisine_score = df.groupby("Cuisine")["Liked"].mean().reset_index()
cuisine_score = cuisine_score.sort_values("Liked", ascending=False)

# Taste similarity: for every pair of flatmates, how often did they rate the same?
# pivot -> one row per recipe, one column per flatmate
table = df.pivot_table(index="Recipe", columns="Flatmate", values="Liked")
names = list(table.columns)
similarity = pd.DataFrame(index=names, columns=names, dtype=float)
best_pair, best_value = None, -1
for a in names:
    for b in names:
        # only recipes that both a and b have rated
        both_rated = table[a].notna() & table[b].notna()
        if not both_rated.any():
            continue                                    # no shared recipes -> leave empty
        same = (table[a][both_rated] == table[b][both_rated]).mean() * 100
        similarity.loc[a, b] = round(same)
        if a < b and same > best_value:
            best_pair, best_value = (a, b), same

# G: key numbers ---------------------------------------------------------------
col1, col2, col3 = st.columns(3)
col1.metric("Favourite cuisine of the flat", cuisine_score.iloc[0]["Cuisine"],
            f"{cuisine_score.iloc[0]['Liked']:.0f} % 👍", border=True)
col2.metric("Ratings that were 👍", f"{df['Liked'].mean():.0f} %", border=True)
if best_pair:
    col3.metric("Most similar taste", f"{best_pair[0]} & {best_pair[1]}",
                f"agree on {best_value:.0f} %", border=True)
else:
    col3.metric("Most similar taste", "–", "needs ratings from 2 flatmates",
                delta_color="off", border=True)

# A: like rate per cuisine and flatmate --------------------------------------------
st.subheader("Which cuisines does each flatmate like?")
per_person = df.groupby(["Flatmate", "Cuisine"])["Liked"].mean().reset_index()
fig = px.bar(per_person, x="Cuisine", y="Liked", color="Flatmate", barmode="group",
             labels={"Liked": "👍 in %"})
st.plotly_chart(lock(fig), width="stretch", config=NO_TOOLBAR)

# Layout only (Claude, 09.12.2026): the two tables side by side
col_cuisine, col_top = st.columns([2, 3], gap="large")

# B: which cuisine works best for the whole flat (table) ------------------------
col_cuisine.subheader("Which cuisine works best for all of us?")
col_cuisine.dataframe(
    cuisine_score,
    hide_index=True,
    width="stretch",
    column_config={
        "Cuisine": "Cuisine",
        "Liked": st.column_config.ProgressColumn(
            "👍 of the whole flat", format="%.0f %%", min_value=0, max_value=100),
    },
)

# Top 10 recipes of the flat (table with links) -----------------------------------
col_top.subheader("Our top 10 recipes")
top = df.groupby(["Recipe", "Cuisine"])["Liked"].mean().reset_index()
top = top.sort_values("Liked", ascending=False).head(10)
top.insert(0, "Rank", range(1, len(top) + 1))      # 1, 2, 3, ...
top["Link"] = [recipe_link(title) for title in top["Recipe"]]
col_top.dataframe(
    top,
    hide_index=True,
    width="stretch",
    column_config={
        "Liked": st.column_config.ProgressColumn(
            "👍 of the flat", format="%.0f %%", min_value=0, max_value=100),
        "Link": st.column_config.LinkColumn("Recipe link", display_text="Open"),
    },
)

# F: taste similarity between flatmates --------------------------------------------
st.subheader("Who has a similar taste?")
st.caption("Share of recipes two flatmates rated the same way – high = good cooking partners.")
fig = px.imshow(similarity, text_auto=True, color_continuous_scale="Oranges",
                zmin=0, zmax=100)
st.plotly_chart(lock(fig), width="stretch", config=NO_TOOLBAR)

# D: cooking time vs calories --------------------------------------------------------
st.subheader("Quick and light – or slow and filling?")
recipe_table = pd.DataFrame({
    "Recipe": [r["title"] for r in recipes],
    "Minutes": [r["ready_in_minutes"] for r in recipes],
    "Calories": [r["calories"] for r in recipes],
    "Cuisine": [r["cuisines"][0] if r["cuisines"] else "Other" for r in recipes],
})
st.caption("Click a point to open the recipe.")
fig = px.scatter(recipe_table, x="Minutes", y="Calories", color="Cuisine",
                 hover_name="Recipe", custom_data=["Recipe"],
                 labels={"Minutes": "Cooking time (min)", "Calories": "kcal per serving"})
# Two guide lines split the chart into four areas, bottom left = quick and light
fig.add_vline(x=30, line_dash="dash", line_color="grey")
fig.add_hline(y=500, line_dash="dash", line_color="grey")
fig.add_annotation(x=15, y=300, text="quick & light", showarrow=False)
event = st.plotly_chart(lock(fig), width="stretch", config=NO_TOOLBAR, on_select="rerun",
                        selection_mode="points", key="scatter")
show_clicked_recipe(event)
