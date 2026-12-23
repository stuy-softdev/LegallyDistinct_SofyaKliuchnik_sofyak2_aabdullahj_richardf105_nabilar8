import json
import urllib.request
from circuits import get_location

def describe(code):
    if code == 0:
        return "Clear"
    if code <= 3:
        return "Cloudy"
    if code <= 48:
        return "Fog"
    if code <= 67:
        return "Rain"
    if code <= 77:
        return "Snow"
    if code <= 82:
        return "Rain"
    if code <= 86:
        return "Snow"
    return "Thunderstorm"


# circuit is the circuit_short_name from OpenF1, like "Monza"
# returns a dictionary, or None if something went wrong
def get_weather(circuit):
    location = get_location(circuit)
    if location is None:
        return None

    url = "https://api.open-meteo.com/v1/forecast"
    url = url + f"?latitude={location[0]}&longitude={location[1]}"
    url = url + "&current=temperature_2m,wind_speed_10m,weather_code"

    try:
        response = urllib.request.urlopen(url, timeout=5)
        data = json.loads(response.read())
        current = data["current"]
        condition = describe(current["weather_code"])
        return {
            "temp": current["temperature_2m"],      # Celsius
            "wind": current["wind_speed_10m"],      # km/h
            "condition": condition,
            "raining": condition == "Rain" or condition == "Thunderstorm",
        }
    except Exception as e:
        print("weather error:", e)
        return None


# run "python3 weather.py" to test it
if __name__ == "__main__":
    print(get_weather("Monza"))
    print(get_weather("Singapore"))
