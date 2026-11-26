from data.states import STATE_ZONES
from data.recipes import RECIPES

def season_for(temp):
    return "Summer" if temp >= 33 else "Winter" if temp <= 19 else "Monsoon"

def evaluate_zscore(age_months, height_cm, weight_kg):
    height_m = height_cm / 100.0
    bmi = weight_kg / (height_m * height_m)
    z_score = round((bmi - 15.8) / 1.15, 2)
    status = "SAM" if z_score < -3.0 else "MAM" if z_score < -2.0 else "Normal"
    return {"status": status, "zScore": z_score, "bmi": round(bmi, 1)}

def build_meal_plan(status, weather, condition=""):
    zone = STATE_ZONES.get(weather["state"], "All")
    cond_lower = condition.lower()
    def score(r):
        pts = 10 if zone in r.get("zones", []) else (4 if "All" in r.get("zones", []) else 0)
        if r["climate"] == weather["season"]: pts += 6
        if status in ("SAM", "MAM") and r["goal"] == "SAM": pts += 7
        if "anemia" in cond_lower and r["goal"] == "Anemia": pts += 9
        return pts

    hcm = sorted([r for r in RECIPES if r["mealType"] == "HCM"], key=score, reverse=True) or RECIPES
    thr = sorted([r for r in RECIPES if r["mealType"] == "THR"], key=score, reverse=True) or RECIPES
    drk = sorted([r for r in RECIPES if r["mealType"] == "Drink"], key=score, reverse=True) or RECIPES
    booster = (
        "🚨 SAM CRITICAL PROTOCOL: Stir 2 tsp Ghee/Oil + 15g crushed peanut-jaggery into every meal."
        if status == "SAM" else
        "⚠️ MAM RECOVERY BOOSTER: Add 1 boiled egg or 20g roasted chana/sattu daily."
        if status == "MAM" else
        "✅ HEALTHY GROWTH MAINTENANCE: Continue standard ICDS Hot Cooked Meal + seasonal fruit."
    )
    return {"meals": [hcm[0], thr[0], drk[0]], "boosterNote": booster}