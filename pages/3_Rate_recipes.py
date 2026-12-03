"""
Page: flatmates rate recipes with 👍 / 👎 – OWNER: Person 3

The ratings are the training data for the ML model (utils/model.py).
Covers graded requirements 4 (interaction) and 5 (machine learning).

--- AI-generated (Claude, 23.11.2026): page outline only; prompt: "skeleton
for a flat-share recipe recommender in Streamlit".

--- AI-assisted (Claude, 02.12.2026): the rating flow and "Train my model"
button written with Claude, reviewed and understood by Eléonore. Prompt:
"implement the Person 3 TODOs: show one unrated recipe at a time with
👍/👎 buttons that save via db.save_rating(), then a train button that calls
model.train_model() and shows its accuracy." -EV ---
"""

import streamlit as st

from utils.db import get_flatmates, get_ratings, get_recipes, init_db, save_rating
from utils.model import MIN_RATINGS, train_model

init_db()
st.title("👍 Rate recipes")

flatmates = get_flatmates()
if not flatmates:
    st.info("Add flatmates first (page 'Flatmates').")
    st.stop()

name_to_id = {mate["name"]: mate["id"] for mate in flatmates}
who_name = st.selectbox("Who is rating?", list(name_to_id.keys()))
flatmate_id = name_to_id[who_name]

recipes = get_recipes()
if not recipes:
    st.info("No recipes cached yet – run a search on 'What's for dinner?' first, "
            "or implement db.get_recipes() / db.save_recipes().")
    st.stop()

# get_ratings() joins in the recipe columns too, so its "id" field is the
# recipe's id – that's how we know which cached recipes this person has
# already rated.
rated_ids = {rating["id"] for rating in get_ratings(flatmate_id)}
unrated = [recipe for recipe in recipes if recipe["id"] not in rated_ids]

st.write(f"**{who_name}:** {len(rated_ids)} rating(s) so far "
         f"(the model needs at least {MIN_RATINGS}).")
st.progress(min(len(rated_ids) / MIN_RATINGS, 1.0))

st.divider()

if unrated:
    recipe = unrated[0]
    col_image, col_info = st.columns([1, 2])
    if recipe.get("image"):
        col_image.image(recipe["image"])
    col_info.markdown(f"### {recipe['title']}")
    col_info.write(
        f"⏱️ {recipe.get('ready_in_minutes', '?')} min · "
        f"🔥 {recipe.get('calories') or '?'} kcal · "
        f"{', '.join(recipe.get('cuisines') or []) or 'no cuisine tag'}"
    )

    col_like, col_dislike = st.columns(2)
    # Separate keys per recipe id so Streamlit doesn't confuse the buttons
    # once the next recipe takes this same spot on screen.
    if col_like.button("👍 Like", key=f"like_{recipe['id']}", use_container_width=True):
        save_rating(flatmate_id, recipe["id"], True)
        st.rerun()
    if col_dislike.button("👎 Dislike", key=f"dislike_{recipe['id']}", use_container_width=True):
        save_rating(flatmate_id, recipe["id"], False)
        st.rerun()
else:
    st.success("You've rated every cached recipe! Search for more on 'What's for dinner?'.")

st.divider()
if st.button("Train my model", disabled=len(rated_ids) < MIN_RATINGS, type="primary"):
    with st.spinner("Training..."):
        accuracy = train_model(flatmate_id)
    if accuracy is None:
        st.warning(f"Still need at least {MIN_RATINGS} ratings to train.")
    else:
        st.success(f"Model trained! Test accuracy: {accuracy:.0%}")
