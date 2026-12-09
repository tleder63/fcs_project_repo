"""
Page: manage flatmates and their preferences – OWNER: TL

Covers graded requirement 4 (user interaction: adding data).

--- AI-generated (Claude, 23.11.2026): add form and list as a working example;
prompt: "skeleton for a flat-share recipe recommender in Streamlit".
TODO parts are written by the team. ---
"""

import sqlite3

import streamlit as st

from utils.constants import CUISINES, DIETS, INTOLERANCES
from utils.db import add_flatmate, delete_flatmate, update_flatmate, get_flatmates, init_db

st.set_page_config(page_title="Flatmates · FlatFood", page_icon="👥", layout="wide")
init_db()
st.title("👥 Flatmates")
st.caption("Who lives in the flat – and what can everyone eat?")

# Layout only (Claude, 09.12.2026): form on the left, overview on the right
col_form, col_list = st.columns([2, 3], gap="large")

# ---------------------------------------------------------------------------
# Adding a flatmate form
# ---------------------------------------------------------------------------
with col_form:
    with st.form("add_flatmate", clear_on_submit=True):
        st.subheader("➕ Add a flatmate")
        name = st.text_input("Name")
        diet = st.selectbox("Diet", DIETS)
        intolerances = st.multiselect("Allergies / intolerances", INTOLERANCES)
        dislikes_text = st.text_input("Ingredients you don't eat (comma-separated)",
                                      placeholder="e.g. mushrooms, olives")
        cuisines = st.multiselect("Favourite cuisines", CUISINES)
        submitted = st.form_submit_button("Add flatmate", type="primary")

    if submitted:
        if not name.strip():
            st.warning("Please enter a name.")
        else:
            try:
                dislikes = [d.strip() for d in dislikes_text.split(",") if d.strip()]
                add_flatmate(name, diet, intolerances, dislikes, cuisines)
                st.success(f"Added {name}!")
            except sqlite3.IntegrityError:
                st.error(f"There is already a flatmate called {name}.")

# ---------------------------------------------------------------------------
# Listing current flatmates and their preferences
# ---------------------------------------------------------------------------
col_list.subheader("🏠 Current flatmates")
flatmates = get_flatmates()
if not flatmates:
    col_list.info("No flatmates yet – add the first one on the left.")

# --- Claude (Anthropic), 08.12.2026: overview table of everyone's restrictions ---
if flatmates:
    overview = []
    for mate in flatmates:
        overview.append({
            "Name": mate["name"],
            "Diet": mate["diet"],
            "Intolerances": ", ".join(mate["intolerances"]) or "–",
            "Doesn't eat": ", ".join(mate["dislikes"]) or "–",
            "Favourite cuisines": ", ".join(mate["cuisines"]) or "–",
        })
    col_list.dataframe(overview, hide_index=True, width="stretch")
    col_list.caption("Open a name below to edit or delete.")

for mate in flatmates:
    with col_list.expander(f"🧑 {mate['name']}  ·  {mate['diet']}"):
        info_left, info_right = st.columns(2)
        info_left.markdown(f"**Diet:** {mate['diet']}  \n"
                           f"**Intolerances:** {', '.join(mate['intolerances']) or '–'}")
        info_right.markdown(f"**Doesn't eat:** {', '.join(mate['dislikes']) or '–'}  \n"
                            f"**Favourite cuisines:** {', '.join(mate['cuisines']) or '–'}")

        # creates a delete button for each flatmate, identifed by their ID
        if st.button("🗑️ Delete flatmate", key=f"delete_{mate['id']}"):
            delete_flatmate(mate["id"])
            st.rerun()

        # editing flatmate preferences (intolerances, dislikes, cuisines)
        with st.form(f"edit_{mate['id']}"):
            st.markdown("**✏️ Edit preferences**")
            new_diet = st.selectbox("Diet", DIETS, index=DIETS.index(mate["diet"]),
                                    key=f"edit_diet_{mate['id']}")
            new_intolerances = st.multiselect("Allergies / intolerances", INTOLERANCES,
                                              default=mate["intolerances"],
                                              key=f"edit_intolerances_{mate['id']}")
            
            new_dislikes_text = st.text_input("Ingredients you don't eat (comma-separated)",
                                              value=", ".join(mate["dislikes"]),
                                              key=f"edit_dislikes_{mate['id']}")
            
            new_cuisines = st.multiselect("Favourite cuisines", CUISINES,
                                          default=mate["cuisines"],
                                          key=f"edit_cuisines_{mate['id']}")

            if st.form_submit_button("Save changes", type="primary"):
                # turning the dislikes into a list
                new_dislikes = [d.strip() for d in new_dislikes_text.split(",") if d.strip()]

                # saving new preferences to the database
                update_flatmate(mate["id"], new_diet, new_intolerances, new_dislikes, new_cuisines)
                st.rerun()