import httpx

from typing import Any

geoUrl = "https://geocoding-api.open-meteo.com/v1/search"
forecastUrl = "https://api.open-meteo.com/v1/forecast"

class WeatherError(Exception):
    pass

async def fetch_weather(city: str) -> dict[str, Any]:
    if not city:
        raise WeatherError("Brak nazwy miasta.")
    async with httpx.AsyncClient(timeout=8.0) as client:
        geo = await geocode_city(client, city)
        forecast = await get_forecast(client, geo)
    return {
        "name": geo["name"],
        "country": geo.get("country", ""),
        "temperature": forecast["current"]["temperature_2m"],
        "windspeed": forecast["current"]["windspeed_10m"],
        "weathercode": forecast["current"]["weathercode"],
        "time": forecast["current"]["time"],
    }

async def geocode_city(client: httpx.AsyncClient, city: str) -> dict[str, Any]:
    params = {"name": city, "count": 1, "language": "pl", "format": "json"}
    resp = await client.get(geoUrl, params=params)
    resp.raise_for_status()
    data = resp.json()
    results = data.get("results") or []
    if not results:
        raise WeatherError(f"Nie znaleziono miasta: {city}")
    return results[0]

async def get_forecast(client: httpx.AsyncClient, geo: dict[str, Any]) -> dict[str, Any]:
    params = {
        "latitude": geo["latitude"],
        "longitude": geo["longitude"],
        "current": ["temperature_2m", "windspeed_10m", "weathercode"],
        "timezone": "auto",
    }
    resp = await client.get(forecastUrl, params=params)
    resp.raise_for_status()
    return resp.json()