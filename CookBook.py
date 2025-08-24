from flask import Flask, request, render_template_string, jsonify, redirect, url_for
import json, os

app = Flask(__name__)

DATA_FILE = "recipes.json"

# ---------- Default recipes (used if recipes.json not found) ----------
DEFAULT_RECIPES = [
    {"name": "Chicken Biryani", "time": 60,
     "ingredients": ["basmati rice","chicken","onion","tomato","yogurt","biryani masala","mint","ghee"],
     "steps": ["Marinate chicken with yogurt and masala 20 mins",
               "Fry onions, add tomatoes & chicken; cook till oil separates",
               "Parboil rice with spices",
               "Layer rice + chicken, add mint & ghee; dum 20 mins"],
     "tip": "Soak rice 30 mins for long grains."},
]

# ------------------- Utility -------------------
def load_recipes():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
        except Exception:
            pass
    return DEFAULT_RECIPES

def save_recipes(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

recipes = load_recipes()

# ------------------- HTML Templates -------------------
HOME_TEMPLATE = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>🍲 Cook Book Assistant</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-light">
<div class="container py-4">
  <h1 class="text-center mb-4">🍲 Cook Book Assistant</h1>

  <form method="get" action="/" class="d-flex mb-3">
    <input id="q" type="text" name="search" class="form-control" placeholder="🔍 Search recipe or ingredient"
           value="{{request.args.get('search','')}}">
    <button type="submit" class="btn btn-primary ms-2">Search</button>
    <a href="{{ url_for('add_recipe') }}" class="btn btn-success ms-2">➕ Add Recipe</a>
  </form>

  {% if results and results|length>0 %}
    <div class="row g-3">
    {% for r in results %}
      <div class="col-md-6">
        <div class="card p-3">
          <h5>{{r['name']}} <span class="badge bg-danger">{{r['time']}} mins</span></h5>
          <p><b>Ingredients:</b> {{", ".join(r['ingredients'])}}</p>
          <p><b>Steps:</b></p>
          <ol>
            {% for s in r['steps'] %}<li>{{s}}</li>{% endfor %}
          </ol>
          <p><b>Tip:</b> 🌟 {{r['tip']}}</p>
        </div>
      </div>
    {% endfor %}
    </div>
  {% elif searched %}
    <div class="alert alert-warning text-center">No recipes found. Try another search!</div>
  {% endif %}
</div>
</body>
</html>
"""

ADD_TEMPLATE = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Add Recipe</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-light">
<div class="container py-4">
  <h1 class="mb-4">➕ Add New Recipe</h1>
  <form method="post" action="{{ url_for('add_recipe') }}">
    <div class="mb-3">
      <label class="form-label">Recipe Name</label>
      <input type="text" name="name" class="form-control" required>
    </div>
    <div class="mb-3">
      <label class="form-label">Time (minutes)</label>
      <input type="number" name="time" class="form-control" required>
    </div>
    <div class="mb-3">
      <label class="form-label">Ingredients (comma separated)</label>
      <input type="text" name="ingredients" class="form-control" required>
    </div>
    <div class="mb-3">
      <label class="form-label">Steps (separate by | )</label>
      <input type="text" name="steps" class="form-control" required>
    </div>
    <div class="mb-3">
      <label class="form-label">Tip</label>
      <input type="text" name="tip" class="form-control">
    </div>
    <button type="submit" class="btn btn-success">Save</button>
    <a href="{{ url_for('index') }}" class="btn btn-secondary">Cancel</a>
  </form>
</div>
</body>
</html>
"""

# ------------------- Routes -------------------
def match_recipe(r, query):
    q = query.lower()
    if q in r['name'].lower():
        return True
    return any(q in ing.lower() for ing in r.get('ingredients', []))

@app.route("/", methods=["GET"])
def index():
    query = request.args.get("search", "").strip()
    searched = bool(query)
    if searched:
        results = [r for r in recipes if match_recipe(r, query)]
    else:
        results = recipes[:10]
    return render_template_string(HOME_TEMPLATE, results=results, searched=searched)

@app.route("/add", methods=["GET","POST"])
def add_recipe():
    global recipes
    if request.method == "POST":
        name = request.form.get("name")
        time = int(request.form.get("time"))
        ingredients = [i.strip() for i in request.form.get("ingredients").split(",") if i.strip()]
        steps = [s.strip() for s in request.form.get("steps").split("|") if s.strip()]
        tip = request.form.get("tip","")
        new_recipe = {"name":name,"time":time,"ingredients":ingredients,"steps":steps,"tip":tip}
        recipes.append(new_recipe)
        save_recipes(recipes)
        return redirect(url_for('index'))
    return render_template_string(ADD_TEMPLATE)

if __name__ == "__main__":
    app.run(debug=True)