"""PoshanDrishti - run: pip install -r requirements.txt && python app.py"""
import os
import threading
import json
from flask import Flask, render_template, request, jsonify

from data.states import STATE_STAPLES, STATE_ZONES, STATE_GEO
from data.recipes import RECIPES
from data.seed import INITIAL_CHILDREN
from data.trends import TRENDS
from services.nutrition import evaluate_zscore, build_meal_plan
from services.weather import fetch_india_weather, fetch_climate_series
from services.chatbot import reply as chat_reply
from services.cardparser import extract_card

# ==============================================================================
# 1. FLASK APP & THREAD-SAFE REGISTRY STORAGE
# ==============================================================================
app = Flask(__name__)
DATA_FILE = os.path.join(os.path.dirname(__file__), "children_registry.json")
_lock = threading.Lock()


def _save(records):
    """Atomic JSON write so concurrent requests never corrupt the registry."""
    tmp = DATA_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    os.replace(tmp, DATA_FILE)


def load_children():
    with _lock:
        if not os.path.exists(DATA_FILE):
            _save(INITIAL_CHILDREN)
        try:
            with open(DATA_FILE, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return list(INITIAL_CHILDREN)


def save_children(records):
    with _lock:
        _save(records)


def num(data, key, lo, hi, default):
    try:
        v = float(data.get(key, default))
    except (TypeError, ValueError):
        raise ValueError(f"'{key}' must be a number")
    if not lo <= v <= hi:
        raise ValueError(f"'{key}' must be between {lo} and {hi}")
    return v


# ==============================================================================
# 2. MAIN PORTAL VIEW & BOOTSTRAP DATA ENDPOINT
# ==============================================================================
@app.route("/")
def index():
    return render_template("index.html")


@app.get("/api/bootstrap")
def bootstrap():
    recs = load_children()
    for r in recs:
        t = evaluate_zscore(r["age"], r["height"], r["weight"])
        r["status"], r["zScore"] = t["status"], t["zScore"]

    cohorts = {"0-1y": [0, 0, 0], "1-3y": [0, 0, 0], "3-5y": [0, 0, 0], "5-6y": [0, 0, 0]}
    for r in recs:
        b = "0-1y" if r["age"] <= 12 else "1-3y" if r["age"] <= 36 else "3-5y" if r["age"] <= 60 else "5-6y"
        cohorts[b][("Normal", "MAM", "SAM").index(r["status"])] += 1

    count = lambda s: sum(r["status"] == s for r in recs)
    return jsonify(
        children=recs,
        recipes=RECIPES,
        staples=STATE_STAPLES,
        zones=STATE_ZONES,
        geo=STATE_GEO,
        trends=TRENDS,
        stats=dict(
            total=len(recs),
            normal=count("Normal"),
            mam=count("MAM"),
            sam=count("SAM"),
            states=len({r["state"] for r in recs}),
            cohorts=cohorts
        )
    )


# ==============================================================================
# 3. CHILD GROWTH ASSESSOR & REGISTRY CRUD ENDPOINTS
# ==============================================================================
@app.post("/api/assess")
def assess():
    d = request.get_json(silent=True) or {}
    try:
        age = num(d, "age", 1, 72, 24)
        height = num(d, "height", 40, 125, 80)
        weight = num(d, "weight", 2, 30, 9)
    except ValueError as e:
        return jsonify(error=str(e)), 400

    name = str(d.get("name", "")).strip()[:60] or "Beneficiary Child"
    w = fetch_india_weather(str(d.get("city", "")).strip())
    if not w:
        return jsonify(error=f"Could not find '{d.get('city')}' in India (or weather service is unreachable)."), 400

    cond = str(d.get("condition", "")).strip()[:120] or "Routine growth check"
    t = evaluate_zscore(age, height, weight)
    plan = build_meal_plan(t["status"], w, cond)

    recs = load_children()
    rec = dict(
        id=max([r["id"] for r in recs] + [100]) + 1,
        name=name,
        age=int(age),
        gender=d.get("gender") if d.get("gender") in ("Male", "Female") else "Female",
        height=height,
        weight=weight,
        city=w["city"],
        state=w["state"],
        status=t["status"],
        zScore=t["zScore"],
        cost=f"₹{plan['meals'][0]['cost']:.2f}",
        condition=cond
    )
    save_children([rec] + recs)
    return jsonify(record=rec, weather=w, triage=t, plan=plan)


@app.delete("/api/children/<int:cid>")
def delete_child(cid):
    save_children([r for r in load_children() if r["id"] != cid])
    return jsonify(deleted=cid)


# ==============================================================================
# 4. 14-DAY CLIMATE-MALNUTRITION EARLY WARNING RADAR
# ==============================================================================
@app.post("/api/radar")
def radar():
    d = request.get_json(silent=True) or {}
    w = fetch_india_weather(str(d.get("city", "")).strip())
    if not w:
        return jsonify(error="Could not resolve that place in India."), 400

    try:
        sam = num(d, "samRate", 0, 60, 10)
    except ValueError as e:
        return jsonify(error=str(e)), 400

    water = {"open": 22, "tap": 10}.get(d.get("water"), 2)
    heat = max(0, (w["temp"] - 30) * 3.5)
    rain = 8 if w["season"] == "Monsoon" else 0

    series = fetch_climate_series(w["lat"], w["lon"])
    if series:
        up = series["tmax"][7:]
        heat = max(heat, (max(up) - 30) * 3.5) if up else heat
        rain = max(rain, 8 if sum(series["rain"][7:]) > 40 else 0)

    score = min(98.0, round(heat + water + rain + sam * 1.4, 1))
    if score >= 65:
        lvl, badge, tip = "High risk", "SAM", "Set up ORS + zinc corners, shift to cooling feeds (sattu/buttermilk), boil all drinking water."
    elif score >= 40:
        lvl, badge, tip = "Moderate watch", "MAM", "Raise Vitamin-A/iron fortification in hot cooked meals; weigh children fortnightly."
    else:
        lvl, badge, tip = "Low / stable", "Normal", "Continue routine monitoring and Poshan Vatika harvesting."

    return jsonify(weather=w, riskScore=score, level=lvl, badge=badge, directive=tip, series=series)


# ==============================================================================
# 5. HEALTH CARD PDF PARSER & POSHAN SAHAYAK AI CHAT ENDPOINTS
# ==============================================================================
@app.post("/api/parse-card")
def parse_card():
    f = request.files.get("file")
    if not f:
        return jsonify(error="No file uploaded"), 400
    try:
        return jsonify(profile=extract_card(f))
    except Exception as e:
        return jsonify(error=f"Could not read file: {e}"), 400


@app.post("/api/chat")
def chat():
    d = request.get_json(silent=True) or {}
    msg = str(d.get("message", "")).strip()[:2000]
    if not msg:
        return jsonify(reply="Please type a question!")
    return jsonify(reply=chat_reply(msg, load_children(), d.get("history"), d.get("cardProfile"), d.get("apiKey")))


# ==============================================================================
# 6. SERVER ENTRYPOINT
# ==============================================================================
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=os.environ.get("FLASK_DEBUG") == "1")