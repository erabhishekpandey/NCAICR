"""The calculations behind the public tools. No Django views in here, so each
formula can be read and tested by itself."""
import datetime as dt
import json
import logging
import math
from functools import lru_cache
from pathlib import Path

import requests
from django.core.cache import cache

log = logging.getLogger(__name__)
DATA = Path(__file__).parent / "data"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
DAYS = [31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


# ---------------------------------------------------------------- climate

@lru_cache
def climate():
    data = json.loads((DATA / "climate.json").read_text(encoding="utf-8"))
    data["by_key"] = {p["key"]: p for p in data["places"]}
    return data


def places():
    return climate()["places"]


def get_place(key):
    return climate()["by_key"].get(key) or climate()["by_key"]["itahari"]


# Rainfall levels that DHM publishes for possible landslides on steep slopes and
# high flow in local rivers: https://dhm.gov.np/hydrology/rainfall-watch-map
DHM_24H_MM = 140
# The levels below are NCAICR's own planning levels, shown as such on the page.
HEAVY_RAIN_MM = 50
HOT_C = 35
VERY_HOT_C = 40
COLD_C = 4
WIND_KMH = 50
DRY_DAY_MM = 1
DRY_SPELL_DAYS = 7

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
FORECAST_FIELDS = [
    "precipitation_sum", "precipitation_probability_max", "temperature_2m_max",
    "temperature_2m_min", "wind_gusts_10m_max",
]


def fetch_forecast(place):
    """Fourteen daily rows, or None when the weather service can't be reached."""
    key = f"forecast:{place['key']}"
    hit = cache.get(key)
    if hit is not None:
        return hit or None
    try:
        reply = requests.get(
            FORECAST_URL,
            params={
                "latitude": place["lat"], "longitude": place["lon"],
                "daily": ",".join(FORECAST_FIELDS),
                "timezone": "Asia/Kathmandu", "forecast_days": 14,
            },
            timeout=8,
        )
        reply.raise_for_status()
        days = parse_forecast(reply.json())
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        log.warning("Forecast unavailable for %s: %s", place["key"], exc)
        cache.set(key, [], 300)  # try again in five minutes
        return None
    cache.set(key, days, 3600)
    return days


def parse_forecast(payload):
    daily = payload["daily"]
    days = []
    for i, day in enumerate(daily["time"]):
        rain, chance, tmax, tmin, gust = (daily[f][i] for f in FORECAST_FIELDS)
        if rain is None or tmax is None or tmin is None:
            continue
        days.append({
            "date": dt.date.fromisoformat(day), "rain": float(rain), "chance": chance,
            "tmax": float(tmax), "tmin": float(tmin), "gust": gust,
        })
    if not days:
        raise ValueError("no usable days")
    return days


def longest_dry_spell(days):
    best = run = 0
    for d in days:
        run = run + 1 if d["rain"] < DRY_DAY_MM else 0
        best = max(best, run)
    return best


def assess(days):
    """Turn a forecast into plain warnings. Level: high, watch or low."""
    def dates(rows):
        labels = [f"{d['date']:%a} {d['date'].day} {d['date']:%b}" for d in rows]
        return ", ".join(labels[:4]) + (f" and {len(labels) - 4} more" if len(labels) > 4 else "")

    risks = []

    def add(name, level, text, advice=""):
        risks.append({"name": name, "level": level, "text": text, "advice": advice})

    extreme = [d for d in days if d["rain"] >= DHM_24H_MM]
    heavy = [d for d in days if HEAVY_RAIN_MM <= d["rain"] < DHM_24H_MM]
    if extreme:
        add("Flood and landslide", "high",
            f"{DHM_24H_MM} mm or more in a day: {dates(extreme)}.",
            "Follow DHM bulletins and your ward office. Move stored grain, seed and animals to higher ground.")
    elif heavy:
        add("Flood and landslide", "watch",
            f"{HEAVY_RAIN_MM} mm or more in a day: {dates(heavy)}.",
            "Clear field drains. Hold back fertiliser and spraying until the rain has passed.")
    else:
        add("Flood and landslide", "low", f"No day reaches {HEAVY_RAIN_MM} mm.")

    very_hot = [d for d in days if d["tmax"] >= VERY_HOT_C]
    hot = [d for d in days if d["tmax"] >= HOT_C]
    if hot:
        add("Heat", "high" if very_hot else "watch",
            f"{VERY_HOT_C if very_hot else HOT_C}°C or hotter: {dates(very_hot or hot)}.",
            "Irrigate in the early morning or evening. Rice and wheat in flower are the most sensitive.")
    else:
        add("Heat", "low", f"Every day stays below {HOT_C}°C.")

    frost = [d for d in days if d["tmin"] <= 0]
    cold = [d for d in days if d["tmin"] <= COLD_C]
    if cold:
        add("Cold and frost", "high" if frost else "watch",
            f"{0 if frost else COLD_C}°C or colder at night: {dates(frost or cold)}.",
            "Cover seedlings overnight. A light evening irrigation can protect potato and vegetables.")
    else:
        add("Cold and frost", "low", f"Every night stays above {COLD_C}°C.")

    dry = longest_dry_spell(days)
    if dry >= DRY_SPELL_DAYS:
        add("Dry spell", "high" if dry >= 14 else "watch", f"{dry} dry days in a row.",
            "Check soil moisture before you irrigate, and mulch vegetables to slow drying.")
    else:
        add("Dry spell", "low", f"The longest dry run is {dry} day{'' if dry == 1 else 's'}.")

    windy = [d for d in days if d["gust"] is not None and d["gust"] >= WIND_KMH]
    if windy:
        add("Strong wind", "watch", f"Gusts of {WIND_KMH} km/h or more: {dates(windy)}.",
            "Stake tall vegetables and secure tunnel plastic.")
    else:
        add("Strong wind", "low", f"No gusts of {WIND_KMH} km/h or more.")
    return risks


# ---------------------------------------------------------------- crop calendar

def months_between(start, end):
    """Months from start to end inclusive, wrapping over the new year."""
    if not start or not end:
        return []
    return [(start - 1 + i) % 12 + 1 for i in range((end - start) % 12 + 1)]


# ---------------------------------------------------------------- land and fertiliser

# Square metres. One ropani is 16 aana, one bigha is 20 kattha.
LAND_UNITS = {
    "ropani": ("Ropani", 508.72),
    "aana": ("Aana", 31.795),
    "bigha": ("Bigha", 6772.63),
    "kattha": ("Kattha", 338.6315),
    "dhur": ("Dhur", 16.931575),
    "hectare": ("Hectare", 10000.0),
    "sqm": ("Square metre", 1.0),
}

# N, P2O5 and K2O in kg per hectare, with where each figure comes from.
DOSES = {
    "rice-irrigated": ("Rice, irrigated", 100, 30, 30, "Krishi Patrika, rice nutrient management",
                       "https://krishipatrika.com/2021/05/21550/"),
    "rice-rainfed": ("Rice, rainfed", 60, 20, 20, "Krishi Patrika, rice nutrient management",
                     "https://krishipatrika.com/2021/05/21550/"),
    "wheat-hill": ("Wheat, mid-hills", 125, 25, 50, "Field study in the mid-hills of Nepal",
                   "https://pmc.ncbi.nlm.nih.gov/articles/PMC8794114"),
    "potato": ("Potato", 100, 100, 60, "Trials at Khumaltar and Bajhang",
               "https://www.sciencedirect.com/science/article/pii/S2405844024106329"),
    "lentil": ("Lentil", 20, 40, 20, "Relay lentil trials in the Terai",
               "https://nepjol.info/index.php/AJN/article/view/70896/54083"),
}


def fertiliser(area_m2, n, p, k):
    """Urea (46% N), DAP (18% N, 46% P2O5) and MOP (60% K2O) for one crop."""
    ha = area_m2 / 10000
    dap = p * ha / 0.46
    n_from_dap = dap * 0.18
    urea = max(0.0, n * ha - n_from_dap) / 0.46
    mop = k * ha / 0.60
    return {
        "dap": dap, "urea": urea, "mop": mop,
        "extra_n": max(0.0, n_from_dap - n * ha),
        "nutrients": (n * ha, p * ha, k * ha),
    }


# ---------------------------------------------------------------- irrigation

# Single crop coefficients from FAO Irrigation and Drainage Paper 56, Table 12.
KC = {
    "rice": ("Rice (flooded)", 1.05, 1.20, 0.90),
    "wheat": ("Wheat", 0.30, 1.15, 0.40),
    "maize": ("Maize", 0.30, 1.20, 0.60),
    "potato": ("Potato", 0.50, 1.15, 0.75),
    "tomato": ("Tomato", 0.60, 1.15, 0.80),
    "cauliflower": ("Cauliflower or cabbage", 0.70, 1.05, 0.95),
    "cucumber": ("Cucumber", 0.60, 1.00, 0.75),
    "bean": ("Green bean", 0.50, 1.05, 0.90),
    "chilli": ("Chilli", 0.60, 1.05, 0.90),
    "lentil": ("Lentil", 0.40, 1.10, 0.30),
}
STAGES = {"ini": "Just planted", "mid": "Full growth and flowering", "end": "Ripening"}
METHODS = {"surface": ("Furrow or flooding", 0.60), "sprinkler": ("Sprinkler", 0.75), "drip": ("Drip", 0.90)}
MID_MONTH_DAY = [15, 46, 75, 105, 135, 166, 196, 227, 258, 288, 319, 349]


def extraterrestrial_radiation(lat, day):
    """Ra in MJ per m2 per day (FAO 56, equation 21)."""
    phi = math.radians(lat)
    dr = 1 + 0.033 * math.cos(2 * math.pi / 365 * day)
    delta = 0.409 * math.sin(2 * math.pi / 365 * day - 1.39)
    ws = math.acos(-math.tan(phi) * math.tan(delta))
    return (24 * 60 / math.pi) * 0.0820 * dr * (
        ws * math.sin(phi) * math.sin(delta) + math.cos(phi) * math.cos(delta) * math.sin(ws)
    )


def reference_et(lat, month, tmax, tmin):
    """ET0 in mm per day by Hargreaves (FAO 56, equation 52)."""
    ra = extraterrestrial_radiation(lat, MID_MONTH_DAY[month - 1]) * 0.408
    return 0.0023 * ((tmax + tmin) / 2 + 17.8) * math.sqrt(max(0.0, tmax - tmin)) * ra


def effective_rain(monthly_mm):
    """The share of a month's rain that a crop can use (FAO's simple formula)."""
    if monthly_mm > 75:
        return 0.8 * monthly_mm - 25
    return max(0.0, 0.6 * monthly_mm - 10)


def irrigation(place, month, crop, stage, method, area_m2, flow_lpm=None, percolation=0.0):
    _, ini, mid, end = KC[crop]
    kc = {"ini": ini, "mid": mid, "end": end}[stage]
    et0 = reference_et(place["lat"], month, place["tmax"][month - 1], place["tmin"][month - 1])
    use = et0 * kc + (percolation if crop == "rice" else 0.0)
    rain = effective_rain(place["rain"][month - 1]) / DAYS[month - 1]
    net = max(0.0, use - rain)
    gross = net / METHODS[method][1]
    litres = gross * area_m2  # 1 mm on 1 m2 is 1 litre
    return {
        "et0": et0, "kc": kc, "use": use, "rain": rain, "net": net, "gross": gross,
        "litres_day": litres, "litres_week": litres * 7,
        "pump_hours_week": litres * 7 / flow_lpm / 60 if flow_lpm else None,
    }


# ---------------------------------------------------------------- solar pump

def solar_pump(litres_day, head_m, sun_hours, pump_eff=0.40, system_eff=0.75):
    """Panel size from the energy needed to lift the water (E = rho g V h)."""
    hydraulic_wh = 1000 * 9.81 * (litres_day / 1000) * head_m / 3600
    electric_wh = hydraulic_wh / pump_eff
    watts = electric_wh / (sun_hours * system_eff)
    return {
        "hydraulic_wh": hydraulic_wh, "electric_wh": electric_wh, "watts": watts,
        "flow_lpm": litres_day / (sun_hours * 60),
    }


# ---------------------------------------------------------------- GitHub Pages copy

def browser_data(*names):
    """What static/pages.js needs to do these calculations in the browser."""
    data = {
        "places": places(), "units": LAND_UNITS, "doses": DOSES, "kc": KC, "methods": METHODS, "days": DAYS,
        "mid_month_day": MID_MONTH_DAY, "forecast_url": FORECAST_URL, "forecast_fields": FORECAST_FIELDS,
        "levels": {"extreme": DHM_24H_MM, "heavy": HEAVY_RAIN_MM, "hot": HOT_C, "very_hot": VERY_HOT_C,
                   "cold": COLD_C, "wind": WIND_KMH, "dry_day": DRY_DAY_MM, "dry_spell": DRY_SPELL_DAYS},
    }
    return {name: data[name] for name in names}
