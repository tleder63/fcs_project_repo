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
.venv\Scripts\activate          # Mac: source .venv/bin/activate

# 2. install packages
pip install -r requirements.txt

# 3. add your API key
#    copy .streamlit/secrets.toml.example to .streamlit/secrets.toml
#    and paste your Spoonacular key into it

# 4. (optional) fill the app with demo data: 4 flatmates, 48 recipes, ratings
python seed_demo.py

# 5. start the app
streamlit run Home.py
```

The SQLite database (`data/flatshare.db`) is created automatically on first start.
For a fresh demo: delete `data/flatshare.db` and `models/*.joblib`, then run
`python seed_demo.py` again. After seeding, press **Train my model** on
*Rate recipes* for each flatmate.

## Pages

| Page | What you can do |
| --- | --- |
| Home | Problem statement and short how-to |
| Flatmates | Add, edit and delete flatmates with diet, intolerances, dislikes and favourite cuisines |
| What's for dinner? | Pick who is eating, filter by cooking time, get ranked recipes; fold out ingredients, mark as cooked, add to favourites or a list, download a shopping list (.txt) |
| Rate recipes | 👍 / 👎 recipes and train a personal ML model |
| Insights | Key numbers, likes per cuisine and flatmate, best cuisines, top 10 recipes, taste similarity, cooking time vs calories |
| Weekly plan | 7 dinners for the week – never the same cuisine twice in a row, nothing cooked in the last 7 days |
| My lists | Favourites, own recipe lists and the cooking history |

## Project structure and owners

| File | What it does | Owner | Graded requirement |
| --- | --- | --- | --- |
| `utils/db.py`, `pages/1_Flatmates.py` | SQLite tables, flatmate management | Tim | 2, 4 |
| `utils/api.py`, `utils/preferences.py`, `pages/2_Whats_for_dinner.py` | Spoonacular API + caching, combining preferences, suggestions | Justus | 2, 4 |
| `utils/model.py`, `pages/3_Rate_recipes.py` | Ratings, ML model, group score | Eléonore | 4, 5 |
| `pages/4_Insights.py`, `Home.py`, README, video | Charts, home page, presentation | Beni | 1, 3 |
| `pages/5_Weekly_plan.py`, `pages/6_My_lists.py`, `seed_demo.py` | Weekly plan, lists/favourites/history, demo data | Justus | 2, 4 |
| `utils/constants.py` | Shared option lists and paths | everyone | – |

Everyone is responsible for comments (req. 6).

## AI use

Per HSG rules, AI-generated code is marked in the source code
(comments `--- AI-generated (Claude …)` or `# --- Claude (Anthropic), <date>: …`).

- **Claude (Anthropic), 23.11.2026:** generated the project skeleton – folder
  structure, database schema, the Spoonacular wrapper, page outlines and
  docstrings. Each file's header says exactly which parts. Prompt: *"skeleton
  for a flat-share recipe recommender in Streamlit"*.
- **Claude (Anthropic), 08.12.2026 – pull request #9** (`feature/insights-demo-data`):
  drafted `pages/4_Insights.py` and `seed_demo.py`.
- **Claude (Anthropic), 08.12.2026 – pull requests #10 and #11** (`feature/ui-polish`):
  drafted the new Insights version, the demo ratings and ingredients in `seed_demo.py`,
  `pages/5_Weekly_plan.py`, `pages/6_My_lists.py`, the history/lists/favourites
  functions in `utils/db.py`, the cooking-time filter in `utils/api.py`, on the dinner
  page the cooking-time slider, ingredient list, actions (cooked / favourite / list),
  variety penalty and shopping list, the overview table on the Flatmates page, steps
  5–6 on the home page, and the wording of user-facing texts (renamed `app.py` →
  `Home.py`).
- Everything else was written by the team.
- **GitHub Copilot (VS Code):** inline suggestions, marked in the code where used.