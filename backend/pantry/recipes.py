"""
Meal suggestions.

Two strategies:
1. Spoonacular "findByIngredients" when SPOONACULAR_API_KEY is configured
   (the stretch goal). Ingredients that expire soonest are listed first so the
   API's ranking favours using them up.
2. A built-in recipe book (below) matched against the pantry, so the feature
   works offline with no API key. Recipes are ranked by how many of their
   ingredients you already have, with a bonus for using soon-to-expire items.
"""
import json
import urllib.parse
import urllib.request
from datetime import date

from django.conf import settings

RECIPE_BOOK = [
    {
        "title": "Veggie Omelette",
        "ingredients": ["eggs", "cheese", "spinach", "onion", "pepper", "mushroom", "tomato"],
        "required": ["eggs"],
        "summary": "Whisk eggs, fold in whatever veggies and cheese you have.",
    },
    {
        "title": "Pasta with Tomato Sauce",
        "ingredients": ["pasta", "tomato", "garlic", "onion", "olive oil", "basil", "parmesan"],
        "required": ["pasta", "tomato"],
        "summary": "Simmer tomatoes with garlic and onion, toss with pasta.",
    },
    {
        "title": "Fried Rice",
        "ingredients": ["rice", "eggs", "carrot", "onion", "peas", "soy sauce", "garlic", "chicken"],
        "required": ["rice"],
        "summary": "Stir-fry day-old rice with eggs and any vegetables or leftover protein.",
    },
    {
        "title": "Chicken Stir-Fry",
        "ingredients": ["chicken", "pepper", "broccoli", "onion", "garlic", "soy sauce", "rice", "carrot"],
        "required": ["chicken"],
        "summary": "Quick high-heat stir-fry of chicken and vegetables served over rice.",
    },
    {
        "title": "Grilled Cheese & Tomato Soup",
        "ingredients": ["bread", "cheese", "butter", "tomato", "onion"],
        "required": ["bread", "cheese"],
        "summary": "Butter-toasted sandwiches with a simple tomato soup.",
    },
    {
        "title": "Banana Pancakes",
        "ingredients": ["banana", "eggs", "flour", "milk", "butter", "sugar"],
        "required": ["banana", "flour"],
        "summary": "Mash ripe bananas into a quick pancake batter.",
    },
    {
        "title": "Quesadillas",
        "ingredients": ["tortilla", "cheese", "chicken", "pepper", "onion", "beans", "salsa"],
        "required": ["tortilla", "cheese"],
        "summary": "Crisp tortillas filled with cheese and whatever else needs using up.",
    },
    {
        "title": "Vegetable Soup",
        "ingredients": ["carrot", "potato", "onion", "celery", "garlic", "tomato", "broth", "spinach"],
        "required": ["carrot", "onion"],
        "summary": "Simmer chopped vegetables in broth. Great for wilting produce.",
    },
    {
        "title": "Yogurt Parfait",
        "ingredients": ["yogurt", "banana", "berries", "granola", "honey", "apple"],
        "required": ["yogurt"],
        "summary": "Layer yogurt with fruit and granola. No cooking needed.",
    },
    {
        "title": "Baked Potato Bar",
        "ingredients": ["potato", "cheese", "butter", "sour cream", "broccoli", "bacon", "onion"],
        "required": ["potato"],
        "summary": "Bake potatoes and top with cheese, veggies and whatever else is around.",
    },
]


def _normalize(name: str) -> str:
    return name.strip().lower()


def _matches(pantry_name: str, ingredient: str) -> bool:
    """Loose match so 'cheddar cheese' matches 'cheese' and 'eggs' matches 'egg'."""
    p, i = _normalize(pantry_name), _normalize(ingredient)
    stem = i[:-1] if i.endswith("s") else i
    return i in p or p in i or stem in p


def suggest_from_recipe_book(items):
    """items: iterable of PantryItem. Returns ranked list of recipe dicts."""
    today = date.today()
    soon_names = [
        i.name for i in items if i.days_until_expiry is not None and 0 <= i.days_until_expiry <= 5
    ]
    names = [i.name for i in items if i.days_until_expiry is None or i.days_until_expiry >= 0]

    results = []
    for recipe in RECIPE_BOOK:
        have = [ing for ing in recipe["ingredients"] if any(_matches(n, ing) for n in names)]
        missing = [ing for ing in recipe["ingredients"] if ing not in have]
        required_ok = all(any(_matches(n, r) for n in names) for r in recipe["required"])
        if not required_ok:
            continue
        uses_expiring = [
            ing for ing in have if any(_matches(n, ing) for n in soon_names)
        ]
        score = len(have) / len(recipe["ingredients"]) + 0.15 * len(uses_expiring)
        results.append(
            {
                "title": recipe["title"],
                "summary": recipe["summary"],
                "have": have,
                "missing": missing,
                "uses_expiring": uses_expiring,
                "score": round(score, 3),
                "source": "built-in",
            }
        )
    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:8]


def suggest_from_spoonacular(items):
    live = sorted(
        (i for i in items if i.days_until_expiry is None or i.days_until_expiry >= 0),
        key=lambda i: (i.expiration_date is None, i.expiration_date),
    )
    ingredients = ",".join(_normalize(i.name) for i in live[:20])
    if not ingredients:
        return []
    params = urllib.parse.urlencode(
        {
            "ingredients": ingredients,
            "number": 8,
            "ranking": 2,  # minimise missing ingredients
            "ignorePantry": "true",
            "apiKey": settings.SPOONACULAR_API_KEY,
        }
    )
    url = f"https://api.spoonacular.com/recipes/findByIngredients?{params}"
    with urllib.request.urlopen(url, timeout=8) as resp:  # noqa: S310 - fixed https host
        data = json.load(resp)
    return [
        {
            "title": r["title"],
            "summary": "",
            "have": [i["name"] for i in r.get("usedIngredients", [])],
            "missing": [i["name"] for i in r.get("missedIngredients", [])],
            "uses_expiring": [],
            "image": r.get("image"),
            "score": 0,
            "source": "spoonacular",
        }
        for r in data
    ]


def suggest_meals(items):
    items = list(items)
    if settings.SPOONACULAR_API_KEY:
        try:
            return suggest_from_spoonacular(items)
        except Exception:  # network/API failure -> fall back gracefully
            pass
    return suggest_from_recipe_book(items)
