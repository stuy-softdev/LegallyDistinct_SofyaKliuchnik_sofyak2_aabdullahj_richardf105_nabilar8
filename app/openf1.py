import urllib.request
import json
import sqlite3
import time

BASE = "https://api.openf1.org/v1/"
DB_FILE = "website.db"

"""
gets data from openf1, and checks the api first so we dont ask our database twice
the query parameter is the part of the url after /v1/
returns list: a list of dictionaries

"""

def get(query):
    url = BASE + query
    db = sqlite3.connect(DB_FILE)
    c = db.cursor
    c.execute("CREATE TABLE IF NOT EXISTS api_cache (url TEXT PRIMARY KEY, body TEXT)")
    # Check if we already saved this url
    c.execute("SELECT body FROM api_cache WHERE url = ?", (url,))
    result = c.fetchone()
    if result is not None:
        db.close()
        return json.loads(result[0])
    #not saved yet, so ask the API
    #(wait 2 seconds first so we stay under the limit of 30 requests per minute)
    time.sleep(2)
    print("fetching", url)
    response = urllib.request.urlopen(url)
    body = response.read().decode()

    #save
    c.execute("INSERT INTO api_cache (url, body) VALUES (?, ?)", (url, body))
    db.commit()
    db.close()
    return json.loads(body)

    }
"""
Returns the middle number of a list (less thrown off by weird outliers than an average)
used for pit stops and base laps
"""
def median(numbers):
    numbers = sorted(numbers)
    middle = len(numbers) // 2
    return numbers[middle]

"""
gets every race in the season
returns a list
 [{"session_key": 9912, "circuit": "Monza", "country": "Italy", "date": "2025-09-07"}, ...]
"""

def get_races(year):
    sessions = get(f"sessions?year={year}&session_name=Race")
    races = []
    for s in sessions:
        race = {}
        race["session_key"] = s["session_key"]
        race["circuit"] = s["circuit_short_name"]
        race["country"] = s["country_name"]
        race["date"] = s["date_start"][:10]     #just the "2025-09-07" part
        races.append(race)
    return races

"""
Nabila's way of taking all the crazy race data and trunkating it into smth sim.py can use
returns dict: {"circuit", "laps", "base_lap", "pit_loss", "stint_laps", "rain_chance", "track_temp"}
MAY EXPAND
"""

def get_circuit():
    session = get(f"sessions?session_key={session_key}")[0]
    laps = get(f"laps?session_key={session_key}")
    pits = get(f"pit?session_key={session_key}")
    stints = get(f"stints?session_key={session_key}")
    weather = get(f"weather?session_key={session_key}")

"""
gets the shape of the track (for drawing it on a canvas AABDULLAH LOOK HERE)
by tracking a driver's location

returns list: [[x,y], [x,y]...] a few hundred points. BTW openf1.py provides x, y, and z coordinates, but we're only using x, y
"""
def get_shape_of_track():
    drivers = get(f"drivers?session_key={session_key}") #first driver in the race
    driver = drivers[0]["driver_number"]
    #find out when the driver started this lap and the next lap
    laps = get(f"laps?session_key={session_key}&driver_number={driver}")
    start = None
    end = None
    for lap in laps:
        if lap["lap_number"] == lap_number:
            start = lap["date_start"]
        if lap["lap_number"] == lap_number + 1:
            end = lap["date_start"]
    if start is None or end is None:
        return []

    #cut off the timezone part ("+00:00") because a "+" breaks the url
    start = start[:19]
    end = end[:19]

    # Get every position recorded between those two times
    points = get(f"location?session_key={session_key}&driver_number={driver}&date>{start}&date<{end}")
    track = []
    for p in points:
        track.append([p["x"], p["y"]])
    return track



if __name__ == "__main__":
    #test code here
    url = "https://api.openf1.org/v1/sessions?year=2025&session_name=Race"
    response = urllib.request.urlopen(url)   # visit the URL
    data = json.loads(response.read())       # turn the text into Python stuff
    #now the data is just a normal python list
    print(len(data)
    print(data[0])
    print(data[0]["circuit_short_name"])
    #note to self, write some test code
