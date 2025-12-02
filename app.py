# from flask import Flask, render_template, request, jsonify, redirect
# import requests

# app = Flask(__name__)

# # --- Clé API Spoonacular ---
# SPOON_API_KEY = "dcbdb27462244b0b8e9d6ae6b1fe0350"

# # --- Page d'accueil ---
# @app.route("/")
# def home():
#     return render_template("index.html")

# # --- Recherche de recettes Spoonacular ---
# @app.route("/search", methods=["POST"])
# def search():
#     data = request.get_json()
#     ingredients = data.get("ingredients", "")

#     url = f"https://api.spoonacular.com/recipes/findByIngredients?ingredients={ingredients}&number=5&apiKey={SPOON_API_KEY}"
#     r = requests.get(url)

#     if r.status_code != 200:
#         return jsonify({"error": "Impossible de récupérer les recettes"}), 500

#     recipes = r.json()

#     # Ajout de tips "healthy"
#     healthy_subs = {
#         "sugar": "honey",
#         "butter": "olive oil",
#         "cream": "yogurt",
#         "salt": "herbs"
#     }

#     for recipe in recipes:
#         recipe["healthy_tips"] = []
#         for bad, good in healthy_subs.items():
#             if bad in recipe.get("title", "").lower():
#                 recipe["healthy_tips"].append(f"Replace {bad} with {good}")

#     return jsonify(recipes)

# # --- Détails d'une recette ---
# @app.route("/recipe/<int:recipe_id>")
# def recipe_details(recipe_id):
#     url = f"https://api.spoonacular.com/recipes/{recipe_id}/information?apiKey={SPOON_API_KEY}"
#     r = requests.get(url)

#     if r.status_code != 200:
#         return "Recipe not found", 404

#     recipe = r.json()

#     # Redirige vers source si instructions manquantes
#     if not recipe.get("instructions") and recipe.get("sourceUrl"):
#         return redirect(recipe["sourceUrl"])

#     return render_template("recipe.html", recipe=recipe)

# if __name__ == "__main__":
#     app.run(debug=True)
from flask import Flask, render_template, request, jsonify, redirect
import requests

app = Flask(__name__)

# --- Clé API Spoonacular ---
SPOON_API_KEY = "dcbdb27462244b0b8e9d6ae6b1fe0350"

# --- Page d'accueil ---
@app.route("/")
def home():
    return render_template("index.html")

# --- Recherche de recettes Spoonacular avec recommandations "healthy" ---
@app.route("/search", methods=["POST"])
def search():
    data = request.get_json()
    ingredients = data.get("ingredients", "")

    url = f"https://api.spoonacular.com/recipes/findByIngredients?ingredients={ingredients}&number=5&apiKey={SPOON_API_KEY}"
    r = requests.get(url)

    if r.status_code != 200:
        return jsonify({"error": "Impossible de récupérer les recettes"}), 500

    recipes = r.json()

    # --- Substitutions et conseils santé ---
    healthy_subs = {
        "sugar": "honey",
        "butter": "olive oil",
        "cream": "yogurt",
        "salt": "herbs",
        "mayonnaise": "avocado",
        "cheese": "cottage cheese",
        "oil": "olive oil"
    }

    healthy_advice = {
        "sugar": "Réduisez le sucre pour une recette plus légère",
        "butter": "Utilisez de l'huile d'olive à la place du beurre",
        "cream": "Privilégiez le yaourt ou lait écrémé",
        "salt": "Ajoutez des herbes pour remplacer le sel",
        "mayonnaise": "Essayez l'avocat comme alternative",
        "cheese": "Choisissez du fromage allégé ou cottage"
    }

    for recipe in recipes:
        recipe["healthy_tips"] = []

        # Analyse du titre
        title_lower = recipe.get("title", "").lower()
        for bad, good in healthy_subs.items():
            if bad in title_lower:
                recipe["healthy_tips"].append(f"Remplacez {bad} par {good}")
                recipe["healthy_tips"].append(healthy_advice.get(bad, ""))

        # Analyse des ingrédients Spoonacular
        for ing in recipe.get("missedIngredients", []) + recipe.get("usedIngredients", []):
            ing_name = ing.get("name", "").lower()
            if ing_name in healthy_subs:
                recipe["healthy_tips"].append(f"Remplacez {ing_name} par {healthy_subs[ing_name]}")
                recipe["healthy_tips"].append(healthy_advice.get(ing_name, ""))

        # --- Score santé : plus il y a de tips, plus la recette est "saine" ---
        recipe["health_score"] = len(recipe["healthy_tips"])

    # --- Tri par score santé décroissant ---
    recipes.sort(key=lambda x: x["health_score"], reverse=True)

    return jsonify(recipes)


# --- Détails d'une recette ---
@app.route("/recipe/<int:recipe_id>")
def recipe(recipe_id):
    url = f"https://api.spoonacular.com/recipes/{recipe_id}/information?apiKey={SPOON_API_KEY}"
    r = requests.get(url)

    if r.status_code != 200:
        return "Recipe not found", 404

    recipe = r.json()

    # Redirige vers source si instructions manquantes
    if not recipe.get("instructions") and recipe.get("sourceUrl"):
        return redirect(recipe["sourceUrl"])

    return render_template("recipe.html", recipe=recipe)

if __name__ == "__main__":
    app.run(debug=True)
