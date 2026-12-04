"""
Combining the preferences of everyone eating tonight – OWNER: Person 2

This is the core idea of the app: several flatmates, one meal that works for all.

Rules we agreed on
------------------
Hard rules (nobody may get something they can't/won't eat) -> UNION
    - intolerances: if ANYONE has one, exclude it for everyone
    - dislikes:     if ANYONE dislikes an ingredient, exclude it
    - diet:         the strictest diet wins (Vegan > Vegetarian > Pescetarian > None)
Soft preferences (only used for ranking, never to filter) -> collect
    - cuisines: count how many people like each cuisine

--- AI-generated (Claude, 23.11.2026): module structure, docstrings and the
expected output format; prompt: "skeleton for a flat-share recipe recommender
in Streamlit". The function bodies are written by the team. ---
"""

# Order from least to most strict
# "Gluten free" is treated as the intolerance "Gluten"
# Ketogenic and Paleo can't be ranked --> added as extra diets

DIET_STRICTNESS = ["None", "Pescetarian", "Vegetarian", "Vegan"]

special_diets = ["Ketogenic", "Paleo"]

def combine_preferences(flatmates: list[dict]) -> dict:
    """Merge the preferences of the selected flatmates into one set of filters.

    Input: list of flatmate dicts as returned by db.get_flatmates().
    Output: a dict whose keys match the arguments of api.search_recipes(), e.g.

        {
            "diet": "Vegetarian",
            "intolerances": ["Peanut", "Dairy"],
            "exclude_ingredients": ["mushrooms"],
            "cuisines": [],            # don't filter by cuisine – see cuisine_votes
        }
    """

    intolerances = []
    dislikes = []
    extra_diets = []
    strictest_diet = "None"

    for person in flatmates:
        # if anyone has an intolerance, it counts for everyone
        for item in person["intolerances"]:
            if item not in intolerances:
                intolerances.append(item)

        # disliked ingredients are excluded
        for item in person["dislikes"]:
            if item not in dislikes:
                dislikes.append(item)

        # diet: strictest wins
        diet = person["diet"]
        if diet == "Gluten Free":
            if "Gluten" not in intolerances:
                intolerances.append("Gluten")
        elif diet in special_diets:
            if diet not in extra_diets:
                extra_diets.append(diet)
        elif diet in DIET_STRICTNESS:
            if DIET_STRICTNESS.index(diet) > DIET_STRICTNESS.index(strictest_diet):
                strictest_diet = diet

    # put diets together e. g. ["Vegan", "Paleo"] --> "Vegan,Paleo"
    all_diets = []
    if strictest_diet != "None":
        all_diets.append(strictest_diet)
    for diet in extra_diets:
        all_diets.append(diet)

    if len(all_diets) == 0:
        diet_filter = None
    else:
        diet_filter = ",".join(all_diets)

    return {
        "diet": diet_filter,
        "intolerances": sorted(intolerances),
        "exclude_ingredients": sorted(dislikes),
        "cuisines": []}

def cuisine_votes(flatmates: list[dict]) -> dict[str, int]:
    """Count how many of the selected flatmates like each cuisine.

    Example: {"Italian": 3, "Thai": 1}. Used to rank recipes and for a chart.
    """
    votes = {}
    for person in flatmates:
        for cuisine in person["cuisines"]:
            if cuisine in votes:
                votes[cuisine] += 1
            else:
                votes[cuisine] = 1

    return votes
