"""
Machine learning – OWNER: Person 3

Covers graded requirement 5 (train and use our own model).

Idea
----
1. Each flatmate rates recipes with 👍 / 👎 (table `ratings`).
2. For each flatmate we train a small classifier that predicts
   P(this person likes the recipe) from recipe features.
3. For the group we combine the individual probabilities:
     - "average":       mean of everyone's probability (best for the group overall)
     - "least_misery":  the LOWEST probability (nobody ends up hating dinner)

Features (suggestion – try what works best)
-------------------------------------------
- one-hot cuisines        (Italian=1, Thai=0, ...)
- one-hot diets           (vegetarian=1, ...)
- ready_in_minutes, calories (numbers; scale them)
- maybe: top-N most common ingredients as 0/1 columns

Model (suggestion): sklearn LogisticRegression or KNeighborsClassifier.
Cold start: with fewer than MIN_RATINGS ratings, a model is meaningless – fall
back to a simple score from the stated preferences instead.

--- AI-generated (Claude, 23.11.2026): module structure, docstrings and function
signatures; prompt: "skeleton for a flat-share recipe recommender in Streamlit".

--- AI-assisted (Claude, 02.12.2026): build_features(), train_model(),
predict_like_probability() and group_score() written with Claude, reviewed
and understood by Eléonore. Prompt: "implement the Person 3 TODOs in
utils/model.py: one-hot features over the fixed cuisine/diet vocabulary so
train and predict always line up, a LogisticRegression per flatmate with a
train/test accuracy check, and a cold-start fallback using the flatmate's
stated cuisine preferences." -EV ---
"""

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

from utils.constants import CUISINES, DIETS, MODELS_DIR
from utils.db import get_flatmates, get_ratings

MIN_RATINGS = 10   # below this, use the fallback score


def build_features(recipes: list[dict]) -> pd.DataFrame:
    """Turn recipe dicts into a numeric feature table (one row per recipe).

    One-hot encoding over the FIXED vocabulary in utils.constants (not just
    whatever cuisines/diets happen to appear in `recipes`) is what keeps
    training and prediction columns identical, as the module docstring
    warns is important – a recipe missing a cuisine just gets a 0 column
    instead of a differently-shaped table.
    """
    rows = []
    for recipe in recipes:
        row = {
            "ready_in_minutes": recipe.get("ready_in_minutes") or 0,
            "calories": recipe.get("calories") or 0,
        }
        recipe_cuisines = recipe.get("cuisines") or []
        recipe_diets = recipe.get("diets") or []
        for cuisine in CUISINES:
            row[f"cuisine_{cuisine}"] = int(cuisine in recipe_cuisines)
        for diet in DIETS:
            row[f"diet_{diet}"] = int(diet in recipe_diets)
        rows.append(row)
    return pd.DataFrame(rows, index=[recipe["id"] for recipe in recipes])


def train_model(flatmate_id: int) -> float | None:
    """Train and save a model for one flatmate. Returns the test accuracy,
    or None if there aren't enough ratings yet (nothing is saved then).
    """
    ratings = get_ratings(flatmate_id)
    if len(ratings) < MIN_RATINGS:
        return None

    # get_ratings() already joins in every recipe column we need, so the
    # rating rows themselves are exactly what build_features() expects.
    features = build_features(ratings)
    labels = [rating["liked"] for rating in ratings]

    X_train, X_test, y_train, y_test = train_test_split(
        features, labels, test_size=0.25, random_state=42
    )
    model = LogisticRegression(max_iter=1000)
    model.fit(X_train, y_train)
    accuracy = model.score(X_test, y_test) if len(X_test) else float("nan")

    MODELS_DIR.mkdir(exist_ok=True)
    joblib.dump(
        {"model": model, "columns": features.columns.tolist()},
        MODELS_DIR / f"flatmate_{flatmate_id}.joblib",
    )
    return accuracy


def predict_like_probability(flatmate_id: int, recipes: list[dict]) -> list[float]:
    """Return P(like) for each recipe for one flatmate.

    Uses the saved model if one exists for this flatmate. Otherwise (cold
    start, fewer than MIN_RATINGS ratings) falls back to a simple score
    based on how many of the flatmate's stated favourite cuisines the
    recipe matches – better than a flat 0.5 for everyone, but clearly
    distinct from a real prediction.
    """
    if not recipes:
        return []

    model_path = MODELS_DIR / f"flatmate_{flatmate_id}.joblib"
    if model_path.exists():
        saved = joblib.load(model_path)
        features = build_features(recipes).reindex(columns=saved["columns"], fill_value=0)
        return list(saved["model"].predict_proba(features)[:, 1])

    flatmate = next((m for m in get_flatmates() if m["id"] == flatmate_id), None)
    liked_cuisines = set(flatmate["cuisines"]) if flatmate else set()
    scores = []
    for recipe in recipes:
        overlap = len(liked_cuisines & set(recipe.get("cuisines") or []))
        scores.append(min(0.5 + 0.15 * overlap, 0.95))
    return scores


def group_score(probabilities: list[float], strategy: str = "least_misery") -> float:
    """Combine the probabilities of all people eating into one group score.

    probabilities: one value per selected flatmate, for ONE recipe.
    "average" rewards the best overall fit; "least_misery" makes sure
    nobody ends up with a recipe they're predicted to dislike.
    """
    if not probabilities:
        return 0.5
    if strategy == "average":
        return sum(probabilities) / len(probabilities)
    return min(probabilities)
