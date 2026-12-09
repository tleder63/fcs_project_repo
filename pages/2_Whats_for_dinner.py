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
# --- Claude (Anthropic), 08.12.2026: imports for history, lists, favourites ---
from utils.db import (FAVOURITES, add_to_list, get_lists, get_recently_cooked_ids,
                      save_cooked)
from utils.model import group_score, predict_like_probability
from utils.preferences import combine_preferences, cuisine_votes

st.set_page_config(page_title="What's for dinner? · FlatFood", page_icon="🍽️", layout="wide")
init_db()
st.title("🍽️ What's for dinner?")
st.caption("Pick who's eating, and FlatFood finds recipes that fit everyone.")

flatmates = get_flatmates()
if not flatmates:
    st.info("Add flatmates first (page 'Flatmates').")
    st.stop()

# 1. Who is eating? -----------------------------------------------------------
# Layout only (Claude, 09.12.2026): all search settings in one box
search_box = st.container(border=True)
names = [m["name"] for m in flatmates]
selected_names = search_box.multiselect("👥 Who's eating tonight?", names, default=names)
col_query, col_number, col_time = search_box.columns(3)
query = col_query.text_input("🔎 Anything specific? (optional)", placeholder="e.g. pasta, curry")
number = col_number.slider("Number of suggestions", 3, 20, 8)
# --- Claude (Anthropic), 08.12.2026: filter by cooking time (120 = no limit) ---
max_minutes = col_time.slider("⏱️ Max. cooking time (minutes)", 10, 120, 120, step=5,
                              help="120 = no limit")
# Internal names stay "least_misery" / "average" (used by model.group_score),
# the user only sees the readable labels.
STRATEGY_LABELS = {"least_misery": "Nobody should dislike it",
                   "average": "Best for the group on average"}
strategy = search_box.radio("⚖️ Group decision", list(STRATEGY_LABELS), horizontal=True,
                    format_func=lambda key: STRATEGY_LABELS[key])

selected = [m for m in flatmates if m["name"] in selected_names]

# 2. Combined filters (used for the search, not shown to the user) ----------
filters = combine_preferences(selected)

# 3. Search + rank ------------------------------------------------------------
# --- Claude (Anthropic), 08.12.2026: results are kept in st.session_state, so the
# buttons on the recipe cards (cooked, favourite, list) still work after a click.
if search_box.button("🔍 Find recipes", type="primary", disabled=not selected):
    time_filter = max_minutes if max_minutes < 120 else None
    with st.spinner("Asking Spoonacular..."):
        recipes = search_recipes_cached(query=query, number=number,
                                        max_ready_time=time_filter, **filters)

    # No recipe found: show active filters
    if not recipes:
        st.warning("No recipe fits everyone's restrictions. "
                   f"Diet: {(filters['diet'] or 'none').replace(',', ', ')} - "
                   f"Without: {', '.join(filters['intolerances'] + filters['exclude_ingredients']) or 'nothing'}. "
                   "Try fewer people, more cooking time or another search term.")
        st.session_state["recipes"] = []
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

    # --- Claude (Anthropic), 08.12.2026: variety – recipes cooked in the last
    # 7 days lose 20 percentage points, so the flat doesn't eat the same all week
    recent_ids = get_recently_cooked_ids(7)
    for recipe in recipes:
        recipe["cooked_recently"] = recipe["id"] in recent_ids
        if recipe["cooked_recently"]:
            recipe["score"] = max(0, recipe["score"] - 0.2)

    recipes.sort(key=lambda r: r["score"], reverse=True)
    st.session_state["recipes"] = recipes

recipes = st.session_state.get("recipes", [])

# only show the diet tags that matter for our flat
important_diets = ["vegan", "lacto ovo vegetarian", "pescatarian",
                   "gluten free", "dairy free", "ketogenic", "paleolithic"]

# --- Claude (Anthropic), 08.12.2026: list names for the "add to list" menu ---
lists = get_lists()
list_names = [lst["name"] for lst in lists]
list_ids = {lst["name"]: lst["id"] for lst in lists}

# Person 2: show recipes as cards, three per row
for i, recipe in enumerate(recipes):
    if i % 3 == 0:                      # new row at the same level at recipe 0, 3, 6, ...
        columns = st.columns(3)
    column = columns[i % 3].container(border=True)

    if recipe.get("image"):
        column.image(recipe["image"])
    column.markdown(f"##### {recipe['title']}")

    calories = recipe.get("calories")  # round calories
    if calories:
        calories = round(calories)
    else:
        calories = "?"
    column.caption(f"⏱️ {recipe.get('ready_in_minutes','?')} min  ·  "
                   f"🔥 {calories} kcal")

    # relevant diets
    shown_diets = []
    for diet in recipe.get("diets", []):
        if diet in important_diets:
            shown_diets.append(diet)
    if shown_diets:
        column.markdown(" ".join(f":green-background[{diet}]" for diet in shown_diets))

    column.progress(recipe["score"], text=f"Group score: {recipe['score']:.0%}")
    # --- Claude (Anthropic), 08.12.2026: hint if the score was lowered for variety ---
    if recipe.get("cooked_recently"):
        column.caption("🔁 Cooked in the last 7 days – score lowered for variety")
    if recipe.get("source_url"):
        column.link_button("📖 Open recipe", recipe["source_url"])

    # --- Claude (Anthropic), 08.12.2026: ingredient list to fold out ---
    with column.expander("🥕 Ingredients"):
        if recipe.get("ingredients"):
            for ingredient in recipe["ingredients"]:
                st.write("• " + ingredient)
        else:
            st.write("No ingredients available.")

    # --- Claude (Anthropic), 08.12.2026: buttons cooked today / favourite / add to list,
    # folded into "Actions" so the cards stay clean ---
    actions = column.expander("⚡ Actions")
    if actions.button("🍳 Cooked today", key=f"cooked_{recipe['id']}"):
        save_cooked(recipe["id"])
        actions.success("Saved to the cooking history.")
    if actions.button("⭐ Favourite", key=f"fav_{recipe['id']}"):
        add_to_list(list_ids[FAVOURITES], recipe["id"])
        actions.success("Added to favourites.")
    chosen_list = actions.selectbox("Add to list", list_names, key=f"list_{recipe['id']}")
    if actions.button("➕ Add to list", key=f"add_{recipe['id']}"):
        add_to_list(list_ids[chosen_list], recipe["id"])
        actions.success(f"Added to {chosen_list}.")

# --- Claude (Anthropic), 08.12.2026: shopping list as a .txt download ---
if recipes:
    st.divider()
    st.subheader("🛒 Shopping list")
    st.caption("Pick the recipes you want to cook – we merge their ingredients.")
    titles = [r["title"] for r in recipes]
    chosen_titles = st.multiselect("Which recipes do you want to cook?", titles)
    shopping = []
    for recipe in recipes:
        if recipe["title"] in chosen_titles:
            for ingredient in recipe.get("ingredients", []):
                if ingredient.lower() not in shopping:      # every item only once
                    shopping.append(ingredient.lower())
    shopping.sort()
    if chosen_titles:
        if shopping:
            shop_columns = st.columns(3)
            for j, item in enumerate(shopping):
                shop_columns[j % 3].checkbox(item, key=f"shop_{item}")
        else:
            st.write("No ingredients available.")
        text = "Shopping list – FlatFood\n\n" + "\n".join("- " + item for item in shopping)
        st.download_button("⬇️ Download as .txt", text, file_name="shopping_list.txt")