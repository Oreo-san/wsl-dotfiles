#!/usr/bin/env python3
"""
Fish greeting — weather script
================================
Fetches current temperature, weather description, and AQI for the machine's
current location (auto-detected from IP via ip-api.com — free, no key needed).

API key is read from:  ~/.config/fish/weather.env
  OPENWEATHERMAP_API_KEY=<your key here>

Get a free key at:  https://openweathermap.org/api
Free tier covers:  Current Weather API + Air Pollution API
Billing concern:   None — 1,000 calls/day free, easily enough for personal use.
"""

import json
import os
import sys
import time
import urllib.request
from pathlib import Path

# ── Paths ─────────────────────────────────────────────────────────────────────
_HOME          = Path.home()
ENV_FILE       = _HOME / ".config" / "fish" / "weather.env"
LOCATION_CACHE = _HOME / ".cache" / "fish_location.json"

# Location cache TTL — refresh at most once per hour
CACHE_TTL_SECONDS = 3600


# ── Env loader ────────────────────────────────────────────────────────────────

def _load_env_file(path: Path) -> dict:
    env = {}
    if not path.exists():
        return env
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


# ── Location detection ────────────────────────────────────────────────────────

def _get_location() -> tuple:
    """
    Return (lat, lon, city) for the machine's current public IP.

    Uses ip-api.com which is:
      - Free (45 req/min limit, more than enough for a terminal greeting)
      - Requires no API key
      - Returns lat, lon, city, and timezone

    Result is cached for CACHE_TTL_SECONDS to avoid repeated calls.
    """
    # Try cache first
    if LOCATION_CACHE.exists():
        try:
            cached = json.loads(LOCATION_CACHE.read_text(encoding="utf-8"))
            if time.time() - cached.get("ts", 0) < CACHE_TTL_SECONDS:
                return cached["lat"], cached["lon"], cached["city"]
        except Exception:
            pass  # stale / corrupt cache — refetch

    # Fetch from ip-api.com
    url = "http://ip-api.com/json?fields=lat,lon,city,country,timezone,status"
    with urllib.request.urlopen(url, timeout=4) as resp:
        data = json.loads(resp.read())

    if data.get("status") != "success":
        raise RuntimeError(f"ip-api returned: {data}")

    lat  = float(data["lat"])
    lon  = float(data["lon"])
    city = data.get("city", "Unknown")

    # Persist to cache
    LOCATION_CACHE.parent.mkdir(parents=True, exist_ok=True)
    LOCATION_CACHE.write_text(
        json.dumps({"lat": lat, "lon": lon, "city": city, "ts": time.time()}),
        encoding="utf-8",
    )

    return lat, lon, city


# ── AQI ───────────────────────────────────────────────────────────────────────

_AQI_LABELS = {
    1: "Good",
    2: "Fair",
    3: "Moderate",
    4: "Poor",
    5: "Very Poor",
}


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    env     = _load_env_file(ENV_FILE)
    api_key = env.get("OPENWEATHERMAP_API_KEY", "")

    if not api_key:
        print("Weather: API key not configured — add OPENWEATHERMAP_API_KEY to ~/.config/fish/weather.env")
        return

    try:
        lat, lon, city = _get_location()

        # ── Current weather ────────────────────────────────────────────────────
        weather_url = (
            f"https://api.openweathermap.org/data/2.5/weather"
            f"?lat={lat}&lon={lon}&appid={api_key}&units=metric"
        )
        with urllib.request.urlopen(weather_url, timeout=5) as resp:
            w = json.loads(resp.read())

        temp = w["main"]["temp"]
        desc = w["weather"][0]["description"].title()

        # ── Air quality ────────────────────────────────────────────────────────
        aqi_url = (
            f"http://api.openweathermap.org/data/2.5/air_pollution"
            f"?lat={lat}&lon={lon}&appid={api_key}"
        )
        with urllib.request.urlopen(aqi_url, timeout=5) as resp:
            a = json.loads(resp.read())

        aqi_index = a["list"][0]["main"]["aqi"]
        aqi_label = _AQI_LABELS.get(aqi_index, "Unknown")

        print(f"{city}: {temp:.1f}°C, {desc} | AQI: {aqi_index} ({aqi_label})")

    except Exception:
        # Never crash the terminal greeting — just show offline
        print("Weather: Sensor Offline")


if __name__ == "__main__":
    main()
