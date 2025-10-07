import requests
from typing import Dict, Any


class WeatherTool:
	BASE_GEOCODE = "https://geocoding-api.open-meteo.com/v1/search"
	BASE_WEATHER = "https://api.open-meteo.com/v1/forecast"

	def lookup(self, location: str) -> Dict[str, Any]:
		if not location.strip():
			return {"error": "location is empty"}
		geo = requests.get(self.BASE_GEOCODE, params={"name": location, "count": 1, "language": "vi"}, timeout=15)
		geo.raise_for_status()
		gj = geo.json()
		if not gj.get("results"):
			return {"error": "no geocode results"}
		g0 = gj["results"][0]
		lat = g0["latitude"]
		lon = g0["longitude"]
		place = g0.get("name")
		country = g0.get("country")
		w = requests.get(self.BASE_WEATHER, params={
			"latitude": lat,
			"longitude": lon,
			"current_weather": True,
			"hourly": ["temperature_2m", "relative_humidity_2m", "precipitation"],
			"timezone": "auto",
		}, timeout=15)
		w.raise_for_status()
		wj = w.json()
		curr = wj.get("current_weather", {})
		hourly = wj.get("hourly", {})
		return {
			"location": {
				"name": place,
				"country": country,
				"latitude": lat,
				"longitude": lon,
			},
			"current_weather": curr,
			"hourly": {
				"time": hourly.get("time", [])[:24],
				"temperature_2m": hourly.get("temperature_2m", [])[:24],
				"relative_humidity_2m": hourly.get("relative_humidity_2m", [])[:24],
				"precipitation": hourly.get("precipitation", [])[:24],
			},
		}
