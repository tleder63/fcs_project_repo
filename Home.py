"""
FlatFood – recipe recommendations for shared flats.  (working title, rename freely)

Home page / entry point. Run with:   streamlit run Home.py
The other pages live in the pages/ folder and appear in the sidebar automatically.

OWNER: Beni (home page text, overall look)

--- AI-generated (Claude, 23.11.2026), prompt: "skeleton for a flat-share recipe
recommender in Streamlit"; reviewed by the team --- (see README, "AI use")
"""

import streamlit as st

from utils.db import get_flatmates, get_ratings, init_db

st.set_page_config(page_title="FlatFood", page_icon="🍲", layout="wide")

# Make sure the database and its tables exist before any page uses them.
init_db()

st.title("🍲 FlatFood")
st.markdown("#### What should we cook tonight – that everyone can and will eat?")
st.caption(
    "Shared flats waste time and food deciding what to cook when flatmates "
    "have different diets, allergies and tastes. FlatFood combines everyone's "
    "preferences and suggests recipes the whole group will like."
)

flatmates = get_flatmates()
col1, col2 = st.columns(2)
col1.metric("👥 Flatmates", len(flatmates), border=True)
col2.metric("👍 Ratings so far", len(get_ratings()), border=True)

# --- Claude (Anthropic), 08.12.2026: steps 5 and 6 added for the new pages ---
# --- Claude (Anthropic), 09.12.2026: steps shown as clickable cards (layout only) ---
st.subheader("How it works")
STEPS = [
    ("pages/1_Flatmates.py", "👥", "Flatmates",
     "Everyone adds their diet, allergies and favourite cuisines."),
    ("pages/2_Whats_for_dinner.py", "🍽️", "What's for dinner?",
     "Tick who's eating tonight and get suggestions."),
    ("pages/3_Rate_recipes.py", "👍", "Rate recipes",
     "👍 / 👎 so the app learns your taste."),
    ("pages/4_Insights.py", "📊", "Insights",
     "See how the flat's tastes compare."),
    ("pages/5_Weekly_plan.py", "📅", "Weekly plan",
     "Get 7 dinners for the week, with variety."),
    ("pages/6_My_lists.py", "📒", "My lists",
     "Favourites, your own recipe lists and what you cooked."),
]
for i, (page, icon, label, text) in enumerate(STEPS):
    if i % 3 == 0:
        columns = st.columns(3)
    with columns[i % 3].container(border=True):
        st.markdown(f"**{i + 1}. {label}**")
        st.caption(text)
        st.page_link(page, label=f"Open {label}", icon=icon)
