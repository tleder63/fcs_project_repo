"""
Page: suggest 7 dinners for the week – OWNER: Person 2

--- AI-generated (Claude, Anthropic, 08.12.2026): whole page; reviewed by the team. ---

Idea: search recipes that fit everyone (same filters as "What's for dinner?"),
rank them with the group score and pick the 7 best – but never the same
cuisine on two days in a row, and nothing cooked in the last 7 days.
"""

import streamlit as st

from utils.api import search_recipes_cached
from utils.db import get_flatmates, get_recently_cooked_ids, init_db
from utils.model import group_score, predict_like_probability
from utils.preferences import combine_preferences

st.set_page_config(page_title="Weekly plan · FlatFood", page_icon="📅", layout="wide")
init_db()
st.title("📅 Weekly plan")
st.caption("Seven dinners that fit everyone – no repeats, and a new cuisine every day.")

flatmates = get_flatmates()
if not flatmates:
    st.info("Add flatmates first (page 'Flatmates').")
    st.stop()

names = [m["name"] for m in flatmates]
col_who, col_button = st.columns([4, 1], vertical_alignment="bottom")
selected_names = col_who.multiselect("👥 Who's eating this week?", names, default=names)
selected = [m for m in flatmates if m["name"] in selected_names]

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

if col_button.button("📅 Plan my week", type="primary", disabled=not selected):
    filters = combine_preferences(selected)
    with st.spinner("Looking for recipes..."):
        recipes = search_recipes_cached(query="", number=30, **filters)

    # group score for every recipe (same as on "What's for dinner?")
    probs_per_person = [predict_like_probability(m["id"], recipes) for m in selected]
    for i, recipe in enumerate(recipes):
        recipe["score"] = group_score([probs[i] for probs in probs_per_person])
    recipes.sort(key=lambda r: r["score"], reverse=True)

    # pick the best recipes one by one, following the two rules
    recent_ids = get_recently_cooked_ids(7)
    plan = []
    last_cuisine = None
    for recipe in recipes:
        cuisine = recipe["cuisines"][0] if recipe["cuisines"] else "Other"
        if recipe["id"] in recent_ids:
            continue                     # cooked this week already
        if cuisine == last_cuisine and cuisine != "Other":
            continue                     # same cuisine as yesterday
        plan.append(recipe)
        last_cuisine = cuisine
        if len(plan) == len(DAYS):
            break

    st.session_state["plan"] = plan

plan = st.session_state.get("plan", [])
if "plan" in st.session_state and len(plan) < len(DAYS):
    st.warning(f"Only found {len(plan)} fitting recipes – try again with fewer people.")

# Layout only (Claude, 09.12.2026): one card per day, four per row
for i, (day, recipe) in enumerate(zip(DAYS, plan)):
    if i % 4 == 0:
        columns = st.columns(4)
    with columns[i % 4].container(border=True):
        cuisine = ", ".join(recipe["cuisines"]) or "no cuisine tag"
        st.markdown(f"**{day}**")
        if recipe.get("image"):
            st.image(recipe["image"])
        st.markdown(f"##### {recipe['title']}")
        st.caption(f"⏱️ {recipe.get('ready_in_minutes', '?')} min · {cuisine} · "
                   f"group score {recipe['score']:.0%}")
        if recipe.get("source_url"):
            st.link_button("📖 Open recipe", recipe["source_url"])

# Shopping list for the whole week: all ingredients of the planned recipes, each only once
if plan:
    shopping = []
    for recipe in plan:
        for ingredient in recipe.get("ingredients", []):
            if ingredient.lower() not in shopping:
                shopping.append(ingredient.lower())
    shopping.sort()
    text = "Shopping list for the week – FlatFood\n\n" + "\n".join("- " + item for item in shopping)
    st.divider()
    st.download_button("🛒 Download shopping list for the week (.txt)", text,
                       file_name="shopping_list_week.txt", disabled=not shopping)