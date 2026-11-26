import requests
from data.states import STATE_STAPLES, ALIASES
from services.nutrition import season_for

LABEL = {"Summer": "Hot season", "Monsoon": "Monsoon", "Winter": "Cool / winter"}

def fetch_india_weather(place):
    if not place:
        return None
    try:
        g = requests.get("https://geocoding-api.open-meteo.com/v1/search",
                         params={"name": place, "count": 10, "language": "en", "format": "json"}, timeout=8).json()
        hits = [r for r in g.get("results", []) if r.get("country_code") == "IN"]
        if not hits:
            return None
        loc = hits[0]
        w = requests.get("https://api.open-meteo.com/v1/forecast", timeout=8,
                         params={"latitude": loc["latitude"], "longitude": loc["longitude"], "current_weather": "true"}).json()["current_weather"]
        state = ALIASES.get(loc.get("admin1"), loc.get("admin1") or "India")
        season = season_for(w["temperature"])
        return dict(city=loc["name"], state=state, lat=round(loc["latitude"], 3), lon=round(loc["longitude"], 3),
                    temp=w["temperature"], wind=w["windspeed"], season=season, climateLabel=LABEL[season],
                    staples=STATE_STAPLES.get(state, "Rice, wheat, pulses & seasonal greens"))
    except (requests.RequestException, KeyError, ValueError):
        return None

def fetch_climate_series(lat, lon):
    try:
        d = requests.get("https://api.open-meteo.com/v1/forecast", timeout=8, params={
            "latitude": lat, "longitude": lon, "daily": "temperature_2m_max,precipitation_sum",
            "past_days": 7, "forecast_days": 7, "timezone": "auto"}).json()["daily"]
        return dict(dates=[x[5:] for x in d["time"]], tmax=d["temperature_2m_max"], rain=[x or 0 for x in d["precipitation_sum"]], today_index=7)
    except (requests.RequestException, KeyError, ValueError):
        return None