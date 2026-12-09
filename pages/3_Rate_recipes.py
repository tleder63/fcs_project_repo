"""
Page: flatmates rate recipes with 👍 / 👎 – OWNER: Person 3

The ratings are the training data for the ML model (utils/model.py).
Covers graded requirements 4 (interaction) and 5 (machine learning).

--- AI-generated (Claude, 23.11.2026): page outline only; prompt: "skeleton
for a flat-share recipe recommender in Streamlit".
"""

import streamlit as st

from utils.db import get_flatmates, get_ratings, get_recipes, init_db, save_rating
from utils.model import MIN_RATINGS, train_model

st.set_page_config(page_title="Rate recipes · FlatFood", page_icon="👍", layout="wide")
init_db()
st.title("👍 Rate recipes")
st.caption("Every 👍 / 👎 teaches FlatFood a bit more about your taste.")

flatmates = get_flatmates()
if not flatmates:
    st.info("Add flatmates first (page 'Flatmates').")
    st.stop()

name_to_id = {mate["name"]: mate["id"] for mate in flatmates}
# Layout only (Claude, 09.12.2026): who + progress on the left, recipe card on the right
col_who, col_card = st.columns([1, 2], gap="large")
who_name = col_who.selectbox("Who is rating?", list(name_to_id.keys()))
flatmate_id = name_to_id[who_name]

recipes = get_recipes()
if not recipes:
    st.info("No recipes yet – run a search on 'What's for dinner?' first.")
    st.stop()

# get_ratings() joins in the recipe columns too, so its "id" field is the
# recipe's id – that's how we know which cached recipes this person has
# already rated.
rated_ids = {rating["id"] for rating in get_ratings(flatmate_id)}
unrated = [recipe for recipe in recipes if recipe["id"] not in rated_ids]

col_who.metric(f"{who_name}'s ratings", len(rated_ids), border=True)
col_who.progress(min(len(rated_ids) / MIN_RATINGS, 1.0),
                 text=f"The model needs at least {MIN_RATINGS}")

if unrated:
    recipe = unrated[0]
    card = col_card.container(border=True)
    col_image, col_info = card.columns([1, 2])
    if recipe.get("image"):
        col_image.image(recipe["image"])
    col_info.markdown(f"### {recipe['title']}")
    col_info.write(
        f"⏱️ {recipe.get('ready_in_minutes', '?')} min · "
        f"🔥 {round(recipe['calories']) if recipe.get('calories') else '?'} kcal · "
        f"{', '.join(recipe.get('cuisines') or []) or 'no cuisine tag'}"
    )

    col_info.caption(f"{len(unrated)} recipe(s) left to rate")
    col_like, col_dislike = card.columns(2)
    # Separate keys per recipe id so Streamlit doesn't confuse the buttons
    # once the next recipe takes this same spot on screen.
    if col_like.button("👍 Like", key=f"like_{recipe['id']}", use_container_width=True):
        save_rating(flatmate_id, recipe["id"], True)
        st.rerun()
    if col_dislike.button("👎 Dislike", key=f"dislike_{recipe['id']}", use_container_width=True):
        save_rating(flatmate_id, recipe["id"], False)
        st.rerun()
else:
    col_card.success("You've rated every saved recipe! Search for more on 'What's for dinner?'.")

col_who.divider()
if col_who.button("🧠 Train my model", disabled=len(rated_ids) < MIN_RATINGS, type="primary"):
    with col_who, st.spinner("Training..."):
        accuracy = train_model(flatmate_id)
    if accuracy is None:
        col_who.warning(f"Still need at least {MIN_RATINGS} ratings, including both likes and dislikes, to train.")
    else:
        col_who.success(f"Model trained! Test accuracy: {accuracy:.0%}")