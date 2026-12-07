"""
Database layer (SQLite) – OWNER: Person 1

Everything that reads or writes the database lives in this file, so the
pages never write SQL themselves. Covers graded requirement 2 (data from a
database) together with utils/api.py.

Tables
------
flatmates     one row per person in the flat and their food preferences
recipes       recipes we already fetched from Spoonacular (acts as a cache)
ratings       which flatmate liked (1) or disliked (0) which recipe
search_cache  which recipe ids a given search returned (saves API quota)

List-like fields (intolerances, dislikes, cuisines, ...) are stored as
comma-separated text, e.g. "Peanut,Dairy". Use to_csv() / from_csv() below.

--- AI-generated (Claude, 23.11.2026): connection, schema and the two example
functions add_flatmate() / get_flatmates(); prompt: "skeleton for a flat-share
recipe recommender in Streamlit". Functions marked TODO are written by the team. ---
"""

import sqlite3
from contextlib import contextmanager

from utils.constants import DATA_DIR, DB_PATH


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def to_csv(items: list[str]) -> str:
    """Turn a list like ["Peanut", "Dairy"] into "Peanut,Dairy" for storage."""
    return ",".join(item.strip() for item in items if item.strip())


def from_csv(text: str | None) -> list[str]:
    """Turn stored text like "Peanut,Dairy" back into ["Peanut", "Dairy"]."""
    if not text:
        return []
    return [item.strip() for item in text.split(",") if item.strip()]


@contextmanager
def get_connection():
    """Open a connection, commit on success, always close.

    Usage:
        with get_connection() as conn:
            conn.execute("SELECT ...")
    """
    DATA_DIR.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row          # rows behave like dicts: row["name"]
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Schema – called once at app start (app.py). Safe to call repeatedly.
# ---------------------------------------------------------------------------
SCHEMA = """
CREATE TABLE IF NOT EXISTS flatmates (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL UNIQUE,
    diet          TEXT,               -- one of constants.DIETS
    intolerances  TEXT,               -- csv, values from constants.INTOLERANCES
    dislikes      TEXT,               -- csv of ingredients, free text
    cuisines      TEXT,               -- csv of favourite cuisines
    created_at    TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS recipes (
    id                INTEGER PRIMARY KEY,   -- Spoonacular recipe id
    title             TEXT NOT NULL,
    image             TEXT,
    ready_in_minutes  INTEGER,
    servings          INTEGER,
    calories          REAL,
    cuisines          TEXT,                  -- csv
    diets             TEXT,                  -- csv
    ingredients       TEXT,                  -- csv of ingredient names
    source_url        TEXT,
    fetched_at        TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ratings (
    flatmate_id  INTEGER NOT NULL REFERENCES flatmates(id) ON DELETE CASCADE,
    recipe_id    INTEGER NOT NULL REFERENCES recipes(id)   ON DELETE CASCADE,
    liked        INTEGER NOT NULL CHECK (liked IN (0, 1)),
    rated_at     TEXT DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (flatmate_id, recipe_id)     -- one rating per person per recipe
);

CREATE TABLE IF NOT EXISTS search_cache (
    query_key    TEXT PRIMARY KEY,           -- e.g. "pasta|Vegetarian|Peanut"
    recipe_ids   TEXT NOT NULL,              -- csv of recipe ids
    fetched_at   TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def init_db() -> None:
    """Create all tables if they don't exist yet."""
    with get_connection() as conn:
        conn.executescript(SCHEMA)


# ---------------------------------------------------------------------------
# Flatmates – two finished examples to copy the pattern from
# ---------------------------------------------------------------------------
def add_flatmate(name: str, diet: str, intolerances: list[str],
                 dislikes: list[str], cuisines: list[str]) -> None:
    """Insert a new flatmate. Raises sqlite3.IntegrityError if the name exists."""
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO flatmates (name, diet, intolerances, dislikes, cuisines) "
            "VALUES (?, ?, ?, ?, ?)",   # ? placeholders protect against SQL injection
            (name.strip(), diet, to_csv(intolerances), to_csv(dislikes), to_csv(cuisines)),
        )


def get_flatmates() -> list[dict]:
    """Return all flatmates as a list of dicts, list fields already split."""
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM flatmates ORDER BY name").fetchall()
    flatmates = []
    for row in rows:
        mate = dict(row)
        for field in ("intolerances", "dislikes", "cuisines"):
            mate[field] = from_csv(mate[field])
        flatmates.append(mate)
    return flatmates


# ---------------------------------------------------------------------------
# Done. (Person 1: TL): the functions below are placeholders
# ---------------------------------------------------------------------------
def update_flatmate(flatmate_id: int, diet: str, intolerances: list[str],
                    dislikes: list[str], cuisines: list[str]) -> None:
    """This function updates a flatmate's preferences in the database. -TL"""
    with get_connection() as conn:
        # update each preference for a specific flatmate id
        conn.execute(
            "UPDATE flatmates SET diet = ?, intolerances = ?, dislikes = ?, cuisines = ? WHERE id = ?",
            (diet, to_csv(intolerances), to_csv(dislikes), to_csv(cuisines), flatmate_id),
        )


def delete_flatmate(flatmate_id: int) -> None:
    """This function deletes a flatmate and all their ratings from the database."""
    with get_connection() as conn:
        # Only delete the row with a specific flatmate id, so that we don't accidentally delete all flatmates. -TL
        conn.execute(
            "DELETE FROM flatmates WHERE id = ?",
            (flatmate_id,),
        )


def save_recipes(recipes: list[dict]) -> None:
    """Saving recipes from the API in the rcipes table."""
    with get_connection() as conn:
        # go through each recipe we got from the API
        for recipe in recipes:
            conn.execute(
                "INSERT OR REPLACE INTO recipes (id, title, image, ready_in_minutes, servings, calories, source_url, cuisines, diets, ingredients) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?) ",

                # using to_csv to be able to store lists in the database cells. -TL
                (recipe["id"], recipe["title"], recipe["image"], recipe["ready_in_minutes"], recipe["servings"], recipe["calories"], recipe["source_url"], to_csv(recipe["cuisines"]), to_csv(recipe["diets"]), to_csv(recipe["ingredients"]) )
            )


def get_recipes(recipe_ids: list[int] | None = None) -> list[dict]:
    """read recipes from database and give them back as a list of dicts, with list fields already split.
    If recipe_ids is None, return all recipes. Otherwise return only the recipes with those ids"""
    with get_connection() as conn:
        if recipe_ids is not None:

            # suggested by GitHub Copilot (VS Code), reviewed and undeerstood by me.
            # -TL: instead of manually creating three placeholders ?, ?, ?; the code looks at how many id's we have an adds the corresponding number of placeholders
            placeholders = ','.join('?' * len(recipe_ids))
            rows = conn.execute(f"SELECT * FROM recipes WHERE id IN ({placeholders})", recipe_ids).fetchall()
        else:
            rows = conn.execute("SELECT * FROM recipes").fetchall()
    recipes = []
    for row in rows:
        recipe = dict(row)
        for field in ("cuisines", "diets", "ingredients"):
            recipe[field] = from_csv(recipe[field])
        recipes.append(recipe)
    return recipes


def save_rating(flatmate_id: int, recipe_id: int, liked: bool) -> None:
    """save the ratings of a flatmate for a recipe. Liked is True if the flatmate liked the recipe, False if they disliked it."""
    with get_connection() as conn:
        # Insert or replace is used so that later ratings overwrite the earlier ones. This is important because we want to be able to change our minds about a recipe. -TL
        conn.execute(
            "INSERT OR REPLACE INTO ratings (flatmate_id, recipe_id, liked) VALUES (?, ?, ?)",
            (flatmate_id, recipe_id, int(liked)),
        )


def get_ratings(flatmate_id: int | None = None) -> list[dict]:
    """Taking the ratings of all flatmates and combining them with the recipe data, so we can show the recipe and who liked it. If flatmate_id is given, only return the ratings of that flatmate."""
    with get_connection() as conn:
        # combine the ratings of a recipe from every flatmate with the recipe data, so we can show the recipe and who liked it. -TL
        rows = conn.execute(
            "SELECT ratings.flatmate_id, ratings.liked, recipes.* "
            "FROM ratings "
            "JOIN recipes ON ratings.recipe_id = recipes.id"
        ).fetchall()

    # turn the rows into dicts and split the list fields
    ratings = []
    for row in rows:
        rating = dict(row)
        for field in ("cuisines", "diets", "ingredients"):
            rating[field] = from_csv(rating[field])
        ratings.append(rating)

    # only keep one flatmate's ratings if a flatmate_id was given
    if flatmate_id is not None:
        ratings = [rating for rating in ratings if rating["flatmate_id"] == flatmate_id]

    return ratings


def get_cached_search(query_key: str) -> list[int] | None:
    """This function checks if a search query has been cached in the database. If it has, it returns the list of recipe IDs associated with that query. If not, it returns None."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT recipe_ids FROM search_cache WHERE query_key = ?",
            (query_key,),
        ).fetchone()

    # if there is no row, return None to indicate that the search is not cached
    if row is None:
        return None

    # the ids are stored as text, so turn them back into numbers
    ids = []
    for id_text in from_csv(row["recipe_ids"]):
        ids.append(int(id_text))
    return ids

def save_cached_search(query_key: str, recipe_ids: list[int]) -> None:
    """this function saves the results of a search query in the database, so that we don't have to call the API again for the same query. It takes a query_key (a string that uniquely identifies the search) and a list of recipe IDs that were returned by the search."""
    # to_csv only works with text, so we turn the numbers into text first -TL
    id_texts = []
    for recipe_id in recipe_ids:
        id_texts.append(str(recipe_id))

    with get_connection() as conn:
        # Insert or replace is used so that later searches overwrite the earlier ones. This is important because using insert would throw an error if the same search is done again. -TL
        conn.execute(
            "INSERT OR REPLACE INTO search_cache (query_key, recipe_ids) VALUES (?, ?)",
            (query_key, to_csv(id_texts)),
        )