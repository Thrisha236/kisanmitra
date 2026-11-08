"""Place search and weather lookups from Open-Meteo (free, no API key, non-commercial use).

Weather data by Open-Meteo.com, licensed CC BY 4.0 - keep the attribution visible in the app.
"""
import calendar
import json
import re
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from functools import lru_cache

GEOCODING = "https://geocoding-api.open-meteo.com/v1/search"
ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"
FORECAST = "https://api.open-meteo.com/v1/forecast"
TIMEOUT_S = 15
ARCHIVE_LAG_DAYS = 7  # the archive trails real time by a few days

# (first month, last month), inclusive. Rabi crosses the new year.
SEASONS = {"kharif": (6, 10), "rabi": (11, 3), "summer": (4, 5)}

# The model only knows these ranges (see data/Crop_recommendation.csv); values outside are clamped and flagged.
DATA_RANGES = {"temperature": (8.0, 44.0), "humidity": (14.0, 100.0), "rainfall": (20.0, 300.0)}


class UpstreamError(Exception):
    """Open-Meteo could not be reached or returned something unusable."""


def _get(url: str, params: dict) -> dict:
    try:
        with urllib.request.urlopen(f"{url}?{urllib.parse.urlencode(params)}", timeout=TIMEOUT_S) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:  # network error, timeout, bad JSON
        raise UpstreamError(str(e)) from e


# Words farmers add that the place service does not know.
FILLER = {"district", "dist", "taluk", "taluka", "tehsil", "mandal", "block", "village", "vill", "city", "town", "state", "india", "in"}
# Well-known official renamings; the place service only knows the new spelling. A short hand-written helper, not a full list.
ALIASES = {
    "bangalore": "bengaluru", "gulbarga": "kalaburagi", "mysore": "mysuru", "belgaum": "belagavi", "bijapur": "vijayapura",
    "shimoga": "shivamogga", "mangalore": "mangaluru", "hubli": "hubballi", "bombay": "mumbai", "madras": "chennai",
    "calcutta": "kolkata", "vizag": "visakhapatnam", "gurgaon": "gurugram", "allahabad": "prayagraj", "baroda": "vadodara",
    "cochin": "kochi", "trivandrum": "thiruvananthapuram", "pondicherry": "puducherry",
}


def _words(text: str) -> list[str]:
    return re.sub(r"[^\w\s]", " ", text.lower()).split()


def _lookup(name: str) -> list[dict]:
    """One geocoder call, duplicates dropped (the same village often appears twice under one district)."""
    name = ALIASES.get(name, name)
    data = _get(GEOCODING, {"name": name, "count": 30, "language": "en", "countryCode": "IN"})
    seen, places = set(), []
    for r in data.get("results", []):
        key = (r.get("name"), r.get("admin2"), r.get("admin1"))
        if key in seen:
            continue
        seen.add(key)
        places.append({"name": r.get("name", ""), "admin2": r.get("admin2"), "admin1": r.get("admin1"),
                       "lat": r["latitude"], "lon": r["longitude"]})
    return places


def search_places(query: str, count: int = 5) -> list[dict]:
    """Search anywhere in India. The service only matches a bare place name, so 'Bidar Karnataka' is tried as
    'Bidar Karnataka', then 'Bidar', and the leftover words pick the right match by state or district."""
    words = [w for w in _words(query) if w not in FILLER][:6]
    for k in range(len(words), 0, -1):
        places = _lookup(" ".join(words[:k]))
        if not places:
            continue
        qualifier = [w for w in words[k:] if len(w) >= 3]
        if qualifier:
            def where(p: dict) -> str:
                return " ".join(_words(f"{p['admin1'] or ''} {p['admin2'] or ''}"))
            narrowed = [p for p in places if all(q in where(p) for q in qualifier)]
            places = narrowed or places  # if nothing matches the extra words, still offer the name itself
        return places[:count]
    return []


SEASONS_AVERAGED = 5  # how many past seasons are averaged, so one odd year does not decide the answer
MIN_SEASONS = 3       # with fewer seasons than this the average is not trusted and the lookup fails


def season_windows(season: str, today: date, n: int = SEASONS_AVERAGED) -> list[tuple[date, date]]:
    """The n most recent complete occurrences of the season that the archive already covers, newest first."""
    first, last = SEASONS[season]
    windows: list[tuple[date, date]] = []
    for start_year in range(today.year, today.year - n - 2, -1):
        end_year = start_year + (1 if last < first else 0)
        start, end = date(start_year, first, 1), date(end_year, last, calendar.monthrange(end_year, last)[1])
        if end <= today - timedelta(days=ARCHIVE_LAG_DAYS):
            windows.append((start, end))
            if len(windows) == n:
                break
    if not windows:
        raise UpstreamError("no completed season window found")
    return windows


def _clamp(name: str, value: float, clamped: list[str]) -> float:
    lo, hi = DATA_RANGES[name]
    if value < lo or value > hi:
        clamped.append(name)
    return min(max(value, lo), hi)


def _one_season(lat: float, lon: float, start: date, end: date) -> dict:
    arch = _get(ARCHIVE, {
        "latitude": lat, "longitude": lon, "start_date": start.isoformat(), "end_date": end.isoformat(),
        "daily": "temperature_2m_mean,precipitation_sum", "hourly": "relative_humidity_2m", "timezone": "auto",
    })
    temps = [x for x in arch["daily"]["temperature_2m_mean"] if x is not None]
    rain = [x or 0.0 for x in arch["daily"]["precipitation_sum"]]
    hum = [x for x in arch["hourly"]["relative_humidity_2m"] if x is not None]
    if not temps or not hum:
        raise UpstreamError("archive returned no data")
    days = (end - start).days + 1
    return {
        "year": start.year,
        "temperature": sum(temps) / len(temps),
        "humidity": sum(hum) / len(hum),
        # Total rain divided by the number of months in the window: the model's "rainfall" is read as mm per month.
        "rainfall": sum(rain) / (days / 30.44),
        "start": start, "end": end,
    }


@lru_cache(maxsize=256)
def _stats(lat: float, lon: float, season: str, today: date) -> dict:
    windows = season_windows(season, today)
    ok: list[dict] = []
    with ThreadPoolExecutor(max_workers=len(windows)) as pool:  # the lookups run side by side, so five cost about one
        for fut in [pool.submit(_one_season, lat, lon, s, e) for s, e in windows]:
            try:
                ok.append(fut.result())
            except (UpstreamError, KeyError):
                pass  # one failed year is tolerated while enough others remain
    if len(ok) < min(MIN_SEASONS, len(windows)):
        raise UpstreamError("too few seasons returned data")
    mean = lambda key: sum(s[key] for s in ok) / len(ok)
    result = {
        "temperature": mean("temperature"),
        "humidity": mean("humidity"),
        "rainfall": mean("rainfall"),
        "window_start": min(s["start"] for s in ok).isoformat(),
        "window_end": max(s["end"] for s in ok).isoformat(),
        "seasons": len(ok),
        # Per-season figures show how much the weather varies from year to year.
        "by_season": sorted(({"year": s["year"], "temperature": round(s["temperature"], 1), "humidity": round(s["humidity"]),
                              "rainfall": round(s["rainfall"])} for s in ok), key=lambda d: d["year"], reverse=True),
    }
    try:
        fc = _get(FORECAST, {"latitude": lat, "longitude": lon, "daily": "precipitation_sum", "forecast_days": 7, "timezone": "auto"})
        result["rain_next7"] = round(sum(x or 0.0 for x in fc["daily"]["precipitation_sum"]), 1)
    except (UpstreamError, KeyError):
        result["rain_next7"] = None  # the forecast is a bonus, never a reason to fail
    return result


def weather_for(lat: float, lon: float, season: str, today: date | None = None) -> dict:
    raw = _stats(round(lat, 2), round(lon, 2), season, today or date.today())
    clamped: list[str] = []
    return {
        "temperature": round(_clamp("temperature", raw["temperature"], clamped), 1),
        "humidity": round(_clamp("humidity", raw["humidity"], clamped)),
        "rainfall": round(_clamp("rainfall", raw["rainfall"], clamped)),
        "raw": {k: round(raw[k], 1) for k in ("temperature", "humidity", "rainfall")},
        "clamped": clamped,
        "rain_next7": raw["rain_next7"],
        "window_start": raw["window_start"],
        "window_end": raw["window_end"],
        "seasons": raw["seasons"],
        "by_season": raw["by_season"],
        "season": season,
    }
