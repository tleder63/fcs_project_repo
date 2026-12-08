"""
Demo data – OWNER: Person 4

Creates 4 flatmates with different restrictions plus some recipes and
ratings, so the demo and the video never start with an empty app.

Run once from the project folder:   python seed_demo.py
(Running it again does no harm: existing flatmates are skipped.)

Code written by Claude
"""

import sqlite3

from utils.db import add_flatmate, get_flatmates, init_db, save_rating, save_recipes

init_db()

# 1. Four flatmates with different diets and intolerances ---------------------
demo_flatmates = [
    # name,   diet,          intolerances,  dislikes,      favourite cuisines
    ("Anna",  "Vegetarian",  ["Peanut"],    ["mushrooms"], ["Italian", "Indian"]),
    ("Ben",   "None",        [],            ["olives"],    ["Mexican", "American"]),
    ("Clara", "Vegan",       ["Soy"],       [],            ["Thai", "Indian"]),
    ("David", "Gluten Free", ["Dairy"],     ["coriander"], ["Italian", "Mexican"]),
]

for name, diet, intolerances, dislikes, cuisines in demo_flatmates:
    try:
        add_flatmate(name, diet, intolerances, dislikes, cuisines)
    except sqlite3.IntegrityError:
        print(f"{name} already exists – skipped")

# 2. Some example recipes (made-up ids, so they don't clash with Spoonacular) -
demo_recipes = [
    # id, title, minutes, calories, cuisine, diets
    (900001, "Pasta al Pomodoro",     25, 520, "Italian", ["vegan"]),
    (900002, "Vegetable Curry",       40, 450, "Indian",  ["vegan", "gluten free"]),
    (900003, "Chicken Tacos",         30, 610, "Mexican", ["dairy free"]),
    (900004, "Thai Green Curry",      35, 480, "Thai",    ["vegan", "gluten free"]),
    (900005, "Cheeseburger",          20, 850, "American", []),
    (900006, "Mushroom Risotto",      45, 560, "Italian", ["lacto ovo vegetarian", "gluten free"]),
    (900007, "Bean Burrito",          25, 590, "Mexican", ["vegan"]),
    (900008, "Palak Paneer",          35, 430, "Indian",  ["lacto ovo vegetarian", "gluten free"]),
    (900009, "Pad Thai",              30, 620, "Thai",    ["dairy free"]),
    (900010, "Margherita Pizza",      50, 780, "Italian", ["lacto ovo vegetarian"]),
    (900011, "Chili sin Carne",       50, 420, "Mexican", ["vegan", "gluten free"]),
    (900012, "Caesar Salad",          15, 380, "American", []),
    (900013, "Lasagne",               60, 720, "Italian", []),
    (900014, "Chana Masala",          35, 410, "Indian",  ["vegan", "gluten free"]),
    (900015, "Beef Enchiladas",       45, 690, "Mexican", []),
    (900016, "Tom Kha Soup",          30, 390, "Thai",    ["gluten free"]),
    (900017, "BBQ Ribs",              90, 950, "American", ["dairy free"]),
    (900018, "Pesto Gnocchi",         25, 580, "Italian", ["lacto ovo vegetarian"]),
    (900019, "Butter Chicken",        40, 640, "Indian",  ["gluten free"]),
    (900020, "Guacamole Bowl",        15, 470, "Mexican", ["vegan", "gluten free"]),
    (900021, "Massaman Curry",        50, 600, "Thai",    ["dairy free"]),
    (900022, "Mac and Cheese",        30, 780, "American", ["lacto ovo vegetarian"]),
    (900023, "Minestrone",            40, 350, "Italian", ["vegan"]),
    (900024, "Dal Tadka",             35, 380, "Indian",  ["vegan", "gluten free"]),
    (900025, "Spaghetti Carbonara",   25, 700, "Italian", []),
    (900026, "Aloo Gobi",             35, 360, "Indian",  ["vegan", "gluten free"]),
    (900027, "Quesadillas",           20, 650, "Mexican", ["lacto ovo vegetarian"]),
    (900028, "Red Thai Curry",        35, 520, "Thai",    ["dairy free"]),
    (900029, "Pulled Pork Burger",    80, 880, "American", []),
    (900030, "Penne Arrabbiata",      25, 510, "Italian", ["vegan"]),
    (900031, "Chicken Tikka Masala",  45, 620, "Indian",  ["gluten free"]),
    (900032, "Fajitas",               30, 590, "Mexican", ["dairy free"]),
    (900033, "Thai Basil Stir Fry",   20, 480, "Thai",    ["dairy free"]),
    (900034, "Pancakes",              20, 560, "American", ["lacto ovo vegetarian"]),
    (900035, "Ravioli",               30, 610, "Italian", ["lacto ovo vegetarian"]),
    (900036, "Vegetable Biryani",     50, 530, "Indian",  ["vegan"]),
    (900037, "Burrito Bowl",          25, 620, "Mexican", ["gluten free"]),
    (900038, "Green Papaya Salad",    15, 280, "Thai",    ["vegan", "gluten free"]),
    (900039, "Fried Chicken",         45, 820, "American", ["dairy free"]),
    (900040, "Risotto alla Milanese", 40, 590, "Italian", ["gluten free"]),
    (900041, "Samosas",               40, 450, "Indian",  ["vegan"]),
    (900042, "Nachos",                15, 740, "Mexican", ["lacto ovo vegetarian"]),
    (900043, "Panang Curry",          35, 560, "Thai",    ["gluten free"]),
    (900044, "Clam Chowder",          40, 480, "American", []),
    (900045, "Focaccia",              90, 420, "Italian", ["vegan"]),
    (900046, "Lamb Rogan Josh",       70, 680, "Indian",  ["gluten free"]),
    (900047, "Tortilla Soup",         35, 390, "Mexican", ["dairy free"]),
    (900048, "Mango Sticky Rice",     30, 450, "Thai",    ["vegan", "gluten free"]),
]

recipes = []
for recipe_id, title, minutes, calories, cuisine, diets in demo_recipes:
    recipes.append({
        "id": recipe_id,
        "title": title,
        "image": None,
        "ready_in_minutes": minutes,
        "servings": 2,
        "calories": calories,
        "cuisines": [cuisine],
        "diets": diets,
        "ingredients": [],
        "source_url": None,
    })
save_recipes(recipes)

# 3. Ratings ------------------------------------------------------------------
#    Main rule: everyone likes their favourite cuisines (clear pattern for the
#    ML model). Plus one personal habit each, so the ratings look more realistic:
#      Anna  also likes quick dishes (30 min or less)
#      Ben   doesn't like light dishes (under 450 kcal), even from his cuisines
#      Clara also likes vegan dishes from any cuisine
#      David doesn't like long dishes (over 50 min), even from his cuisines
for mate in get_flatmates():
    for recipe in recipes:
        liked = recipe["cuisines"][0] in mate["cuisines"]
        if mate["name"] == "Anna" and recipe["ready_in_minutes"] <= 30:
            liked = True
        if mate["name"] == "Ben" and recipe["calories"] < 450:
            liked = False
        if mate["name"] == "Clara" and "vegan" in recipe["diets"]:
            liked = True
        if mate["name"] == "David" and recipe["ready_in_minutes"] > 50:
            liked = False
        save_rating(mate["id"], recipe["id"], liked)

print(f"Done: {len(get_flatmates())} flatmates, {len(recipes)} recipes, ratings saved.")