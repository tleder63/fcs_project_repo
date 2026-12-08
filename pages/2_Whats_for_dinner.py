"""
Page: pick who's eating tonight and get recipe suggestions – OWNER: Person 2
(ranking by the ML group score comes from Person 3's utils/model.py)

Covers graded requirements 2 (API data) and 4 (user interaction).

--- AI-generated (Claude, 23.11.2026): page layout and the flow between the
modules; prompt: "skeleton for a flat-share recipe recommender in Streamlit".
TODO parts are written by the team. ---
"""

import streamlit as st

from utils.api import search_recipes_cached
from utils.db import get_flatmates, init_db
from utils.model import group_score, predict_like_probability
from utils.preferences import combine_preferences, cuisine_votes

init_db()
st.title("🍽️ What's for dinner?")

flatmates = get_flatmates()
if not flatmates:
    st.info("Add flatmates first (page 'Flatmates').")
    st.stop()

# 1. Who is eating? -----------------------------------------------------------
names = [m["name"] for m in flatmates]
selected_names = st.multiselect("Who's eating tonight?", names, default=names)
query = st.text_input("Anything specific? (optional)", placeholder="e.g. pasta, curry")
number = st.slider("Number of suggestions", 3, 20, 8)
# Internal names stay "least_misery" / "average" (used by model.group_score),
# the user only sees the readable labels.
STRATEGY_LABELS = {"least_misery": "Nobody should dislike it",
                   "average": "Best for the group on average"}
strategy = st.radio("Group decision", list(STRATEGY_LABELS), horizontal=True,
                    format_func=lambda key: STRATEGY_LABELS[key])

selected = [m for m in flatmates if m["name"] in selected_names]

# 2. Combined filters (used for the search, not shown to the user) ----------
filters = combine_preferences(selected)

# 3. Search + rank ------------------------------------------------------------
if st.button("Find recipes", type="primary", disabled=not selected):
    with st.spinner("Asking Spoonacular..."):
        recipes = search_recipes_cached(query=query, number=number, **filters)

    # No recipe found: show active filters
    if not recipes:
        st.warning("No recipe fits everyone's restrictions. "
                   f"Diet: {(filters['diet'] or 'none').replace(',', ', ')} - "
                   f"Without: {', '.join(filters['intolerances'] + filters['exclude_ingredients']) or 'nothing'}. "
                   "Try fewer people or another search term.")
        st.stop()

    # Probability per person per recipe, then one group score per recipe.
    probs_per_person = {m["id"]: predict_like_probability(m["id"], recipes) for m in selected}
    for i, recipe in enumerate(recipes):
        recipe["score"] = group_score([probs[i] for probs in probs_per_person.values()], strategy)
    
    # Person 2: bonus for cuisines the flat likes (at most +10 percentage points)
    votes = cuisine_votes(selected)
    for recipe in recipes:
        likes = 0
        for cuisine in recipe.get("cuisines", []):
            likes += votes.get(cuisine, 0)
        bonus = min(0.1, 0.1 * likes / len(selected))
        recipe["score"] = min(1, recipe["score"] + bonus)
    recipes.sort(key=lambda r: r["score"], reverse=True)

    # only show the diet tags that matter for our flat
    important_diets = ["vegan", "lacto ovo vegetarian", "pescatarian",
                       "gluten free", "dairy free", "ketogenic", "paleolithic"]
    
    # Person 2: show recipes as cards, three per row
    for i, recipe in enumerate(recipes):
        if i % 3 == 0:                      # new row at the same level at recipe 0, 3, 6, ...
            columns = st.columns(3)
        column = columns[i % 3].container(border=True)
        
        if recipe.get("image"):
            column.image(recipe["image"])
        column.markdown(f"**{recipe['title']}**")
        
        calories = recipe.get("calories")  # round calories
        if calories:
            calories = round(calories)
        else:
            calories = "?"
        column.write(f"⏱️ {recipe.get('ready_in_minutes','?')} min "
                     f"🔥 {calories} kcal")

        # relevant diets
        shown_diets = []                    
        for diet in recipe.get("diets", []):
            if diet in important_diets:
                shown_diets.append(diet)
        if shown_diets:
            column.caption("Suitable for: " + ", ".join(shown_diets))
            
        column.write(f"Group score: {recipe['score']:.0%}")
        if recipe.get("source_url"):
            column.markdown(f"[Open recipe]({recipe['source_url']})")