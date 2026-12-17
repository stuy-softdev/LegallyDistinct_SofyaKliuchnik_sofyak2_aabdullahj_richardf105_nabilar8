import urllib.request
import json

BASE = "https://api.openf1.org/v1/"

def get(endpoint, query):
    url = BASE + endpoint + "?" + query
    response = urllib.request.urlopen(url)
    return json.loads(response.read())

def peek(endpoint, query):
    data = get(endpoint, query)
    print("=====", endpoint, query)
    print("records:", len(data))
    if data:
        print(json.dumps(data[0], indent=2))
    return data

#1. list the 2024 races
races = peek("sessions", "year=2024&session_name=Race")
for r in races:
    print(r["session_key"], r["country_name"], r["circuit_short_name"], r["date_start"])

#pick one race to play with
key = races[0]["session_key"]

#who drove
drivers = peek("drivers", "session_key=" + str(key))
num = drivers[0]["driver_number"]

#one driver's laps, tire stints and pit stops
peek("laps", "session_key=" + str(key) + "&driver_number=" + str(num))
peek("stints", "session_key=" + str(key) + "&driver_number=" + str(num))
peek("pit", "session_key=" + str(key) + "&driver_number=" + str(num))

# the race around them
peek("weather", "session_key=" + str(key))
peek("race_control", "session_key=" + str(key))
peek("team_radio", "session_key=" + str(key) + "&driver_number=" + str(num))
peek("starting_grid", "session_key=" + str(key))
peek("session_result", "session_key=" + str(key))
