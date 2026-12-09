"""
Demo data – OWNER: Person 4

Creates 4 flatmates with different restrictions plus some recipes and
ratings, so the demo and the video never start with an empty app.

Run once from the project folder:   python seed_demo.py
(Running it again does no harm: existing flatmates are skipped.)

--- AI-generated (Claude, Anthropic, 08.12.2026): whole file; reviewed by the team. ---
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

# --- Claude (Anthropic), 08.12.2026: a few main ingredients per demo recipe,
# so the ingredient list and the shopping list also work without the API ---
demo_ingredients = {
    "Pasta al Pomodoro": ["spaghetti", "tomatoes", "garlic", "basil"],
    "Vegetable Curry": ["potatoes", "carrots", "coconut milk", "curry paste"],
    "Chicken Tacos": ["chicken breast", "tortillas", "tomatoes", "onion"],
    "Thai Green Curry": ["green curry paste", "coconut milk", "tofu", "rice"],
    "Cheeseburger": ["beef patty", "burger buns", "cheddar", "lettuce"],
    "Mushroom Risotto": ["risotto rice", "mushrooms", "parmesan", "onion"],
    "Bean Burrito": ["black beans", "tortillas", "rice", "salsa"],
    "Palak Paneer": ["spinach", "paneer", "onion", "garlic"],
    "Pad Thai": ["rice noodles", "eggs", "peanuts", "bean sprouts"],
    "Margherita Pizza": ["pizza dough", "tomatoes", "mozzarella", "basil"],
    "Chili sin Carne": ["kidney beans", "tomatoes", "bell pepper", "onion"],
    "Caesar Salad": ["romaine lettuce", "parmesan", "croutons", "chicken breast"],
    "Lasagne": ["lasagne sheets", "minced beef", "tomatoes", "mozzarella"],
    "Chana Masala": ["chickpeas", "tomatoes", "onion", "garam masala"],
    "Beef Enchiladas": ["minced beef", "tortillas", "cheddar", "salsa"],
    "Tom Kha Soup": ["coconut milk", "mushrooms", "lemongrass", "chicken breast"],
    "BBQ Ribs": ["pork ribs", "bbq sauce", "potatoes", "corn"],
    "Pesto Gnocchi": ["gnocchi", "basil pesto", "parmesan", "cherry tomatoes"],
    "Butter Chicken": ["chicken breast", "tomatoes", "cream", "rice"],
    "Guacamole Bowl": ["avocado", "rice", "black beans", "lime"],
    "Massaman Curry": ["beef", "potatoes", "coconut milk", "peanuts"],
    "Mac and Cheese": ["macaroni", "cheddar", "milk", "butter"],
    "Minestrone": ["vegetable broth", "carrots", "beans", "pasta"],
    "Dal Tadka": ["red lentils", "tomatoes", "garlic", "cumin"],
    "Spaghetti Carbonara": ["spaghetti", "eggs", "bacon", "parmesan"],
    "Aloo Gobi": ["potatoes", "cauliflower", "onion", "turmeric"],
    "Quesadillas": ["tortillas", "cheddar", "bell pepper", "onion"],
    "Red Thai Curry": ["red curry paste", "coconut milk", "chicken breast", "rice"],
    "Pulled Pork Burger": ["pork shoulder", "burger buns", "bbq sauce", "coleslaw"],
    "Penne Arrabbiata": ["penne", "tomatoes", "garlic", "chili"],
    "Chicken Tikka Masala": ["chicken breast", "yogurt", "tomatoes", "rice"],
    "Fajitas": ["chicken breast", "bell pepper", "tortillas", "onion"],
    "Thai Basil Stir Fry": ["chicken breast", "thai basil", "rice", "soy sauce"],
    "Pancakes": ["flour", "eggs", "milk", "maple syrup"],
    "Ravioli": ["ravioli", "butter", "sage", "parmesan"],
    "Vegetable Biryani": ["basmati rice", "carrots", "peas", "biryani spices"],
    "Burrito Bowl": ["rice", "black beans", "corn", "salsa"],
    "Green Papaya Salad": ["green papaya", "lime", "chili", "peanuts"],
    "Fried Chicken": ["chicken thighs", "flour", "eggs", "potatoes"],
    "Risotto alla Milanese": ["risotto rice", "saffron", "parmesan", "onion"],
    "Samosas": ["pastry dough", "potatoes", "peas", "cumin"],
    "Nachos": ["tortilla chips", "cheddar", "salsa", "jalapenos"],
    "Panang Curry": ["panang curry paste", "coconut milk", "beef", "rice"],
    "Clam Chowder": ["clams", "potatoes", "cream", "onion"],
    "Focaccia": ["flour", "olive oil", "rosemary", "yeast"],
    "Lamb Rogan Josh": ["lamb", "yogurt", "onion", "rice"],
    "Tortilla Soup": ["tomatoes", "tortilla chips", "black beans", "avocado"],
    "Mango Sticky Rice": ["sticky rice", "mango", "coconut milk", "sugar"],
}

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
        "ingredients": demo_ingredients.get(title, []),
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