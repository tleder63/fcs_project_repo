"""
Page: favourites, own recipe lists and cooking history – OWNER: Person 2

--- AI-generated (Claude, Anthropic, 08.12.2026): whole page; reviewed by the team. ---

Recipes are added to lists with the buttons on "What's for dinner?".
"""

import sqlite3

import pandas as pd
import streamlit as st

from utils.db import (FAVOURITES, create_list, delete_list, get_cooked,
                      get_list_recipes, get_lists, init_db, remove_from_list)

st.set_page_config(page_title="My lists · FlatFood", page_icon="📒", layout="wide")
init_db()
st.title("📒 My lists")
st.caption("Favourites, your own recipe collections and everything you've cooked.")

# Layout only (Claude, 09.12.2026): lists on the left, cooking history on the right
col_lists, col_history = st.columns([3, 2], gap="large")

# 1. Create a new list -------------------------------------------------------------
with col_lists.expander("➕ Create a new list"):
    with st.form("new_list", clear_on_submit=True):
        new_name = st.text_input("New list", placeholder="e.g. Quick weekday meals")
        if st.form_submit_button("Create list", type="primary"):
            if not new_name.strip():
                st.warning("Please enter a name.")
            else:
                try:
                    create_list(new_name)
                    st.success(f"Created list '{new_name}'.")
                except sqlite3.IntegrityError:
                    st.error("A list with this name already exists.")

# 2. Show one list -------------------------------------------------------------------
lists = get_lists()
chosen = col_lists.selectbox("📂 Show list", lists, format_func=lambda lst: lst["name"])
recipes = get_list_recipes(chosen["id"])

list_box = col_lists.container(border=True)
if not recipes:
    list_box.info("This list is empty – add recipes on 'What's for dinner?'.")
for recipe in recipes:
    col_title, col_button = list_box.columns([4, 1], vertical_alignment="center")
    if recipe.get("source_url"):
        col_title.markdown(f"[{recipe['title']}]({recipe['source_url']})")
    else:
        col_title.write(recipe["title"])
    if col_button.button("✖ Remove", key=f"remove_{chosen['id']}_{recipe['id']}"):
        remove_from_list(chosen["id"], recipe["id"])
        st.rerun()

# the favourites list always stays, all other lists can be deleted
if chosen["name"] != FAVOURITES:
    if col_lists.button(f"🗑️ Delete list '{chosen['name']}'"):
        delete_list(chosen["id"])
        st.rerun()

# 3. Cooking history -------------------------------------------------------------------
col_history.subheader("🍳 What we cooked")
history = get_cooked()
if history:
    table = pd.DataFrame(history)[["cooked_on", "title"]]
    table.columns = ["Date", "Recipe"]
    col_history.dataframe(table, hide_index=True, width="stretch")
else:
    col_history.info("Nothing cooked yet – use the 'Cooked today' button on 'What's for dinner?'.")