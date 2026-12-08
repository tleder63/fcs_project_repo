# FlatFood 🍲 – recipe recommendations for shared flats

*(working title)* – FCS group project, HSG, autumn 2026.

**Problem:** In a shared flat, people have different diets, allergies and tastes.
Deciding what to cook together takes time and often ends in compromise meals
nobody really likes. FlatFood stores each flatmate's preferences, combines them
for whoever is eating tonight, fetches matching recipes from the Spoonacular API
and ranks them with a machine-learning model trained on each flatmate's ratings.

## How to run

```
# 1. create and activate a virtual environment (once)
python -m venv .venv
.venv\Scripts\activate # Mac: source .venv/bin/activate

# 2. install packages
pip install -r requirements.txt

# 3. add your API key
# copy .streamlit/secrets.toml.example to .streamlit/secrets.toml
# and paste your Spoonacular key into it

# 4. start the app
streamlit run Home.py
```

The SQLite database (`data/flatshare.db`) is created automatically on first start.

## Project structure and owners

| File | What it does | Owner | Graded requirement |
| --- | --- | --- | --- |
| `utils/db.py`, `pages/1_Flatmates.py` | SQLite tables, flatmate management | Tim | 2, 4 |
| `utils/api.py`, `utils/preferences.py`, `pages/2_Whats_for_dinner.py` | Spoonacular API + caching, combining preferences, suggestions | Justus | 2, 4 |
| `utils/model.py`, `pages/3_Rate_recipes.py` | Ratings, ML model, group score | Eléonore | 4, 5 |
| `pages/4_Insights.py`, `Home.py`, README, video | Charts, home page, presentation | Beni | 1, 3 |
| `utils/constants.py` | Shared option lists and paths | everyone | – |

Everyone is responsible for comments (req. 6).

## Status

Done: database layer and flatmate management (Tim); API integration, preference
combining and the dinner page (Justus); the ML model and rating page (Eléonore).

Still open (Beni): Insights page charts (2–3), demo data so the app isn't empty
for the presentation, and the contribution matrix / AI-use slide for the video
(that last one is on everyone, not just Beni).

Search the code for `TODO` to find any remaining open spot (VS Code: Ctrl+Shift+F).

## AI use

Per HSG rules, AI-generated code is marked in the source code.

**Claude (Anthropic), 23.11.2026:** generated the project skeleton – folder
structure, database schema, the Spoonacular wrapper, page outlines and
docstrings. Each file's header says exactly which parts. Prompt: *"skeleton
for a flat-share recipe recommender in Streamlit"*.

VS Code copilot (Automatic)