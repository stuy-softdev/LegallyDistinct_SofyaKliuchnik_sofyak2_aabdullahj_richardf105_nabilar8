import urllib.request
import urllib.error
import json
import sqlite3
import time
from datetime import datetime, timedelta

BASE = "https://api.openf1.org/v1/"
DB_FILE = "website.db"
"""
all test cases put directly under the function, to test put into if __main__ at the bottom
"""

"""
gets data from openf1, and checks the api first so we dont ask our database twice
the query parameter is the part of the url after /v1/
returns list: a list of dictionaries

"""

def get(query):
    url = BASE + query
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS openf1_cache (url TEXT PRIMARY KEY, body TEXT)")
    #check if we already saved this url
    c.execute("SELECT body FROM openf1_cache WHERE url = ?", (url,))
    result = c.fetchone()
    if result is not None:
        db.close()
        return json.loads(result[0])
    #not saved yet, so ask the API
    #(wait 2 seconds first so we stay under the limit of 30 requests per minute)
    time.sleep(2)
    print("fetching", url)
    try:
        response = urllib.request.urlopen(url)
        body = response.read().decode()
    except urllib.error.HTTPError as e:
        db.close()
        if e.code == 404:       #openf1 says 404 when nothing matches, like a race with no safety car
            return []
    #save
    c.execute("INSERT INTO openf1_cache (url, body) VALUES (?, ?)", (url, body))
    db.commit()
    db.close()
    return json.loads(body)

    # # get test Cases (run x2, 2nd time shouldn't print "fetching" because it's saved in website.db):
    # print(len(get("sessions?year=2026&session_name=Race"))) # -> 25
    # print(get("sessions?year=1990")) # -> []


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
    today = time.strftime("%Y-%m-%d")#so we skip races that got cancelled or didn't happen yet
    for s in sessions:
        if s.get("is_cancelled") or s["date_start"][:10] >= today:
            continue
        race = {}
        race["session_key"] = s["session_key"]
        race["circuit"] = s["circuit_short_name"]
        race["country"] = s["country_name"]
        race["date"] = s["date_start"][:10]     #just the "2025-09-07" part
        races.append(race)
    return races

    # # get_races tests:
    # races = get_races(2026)
    # print(len(races)) # -> 23 (25 minus the 2 cancelled ones)
    # print(races[0]["circuit"]) # -> Melbourne
    # for r in races:
    #     if r["circuit"] == "Sakhir" or r["circuit"] == "Jeddah":
    #         print("IT DOENST WORK AHSAHSLAJELAJELJALEJ") # -> pls dont print this or else its cooked

"""
THE FOLLOWING ARE ALL HELPER FUNCTIONS OF get_circuit
"""

"""
returns how many laps the race was (the highest lap number anyone did)
"""
def count_laps(laps):
    total = 0
    for lap in laps:
        if lap["lap_number"] is not None and lap["lap_number"] > total:
            total = lap["lap_number"]
    return total

"""
returns how long a normal lap takes, skipping laps with no time, lap 1, lap after a pit stop, slower laps that were probably behind a safety car
"""
def typical_lap_time(laps):
    times = []
    for lap in laps:
        if lap["lap_duration"] is not None and lap["lap_number"] > 1 and not lap["is_pit_out_lap"]:
            times.append(lap["lap_duration"])
    if len(times) == 0:
        return 90.0

    fastest = min(times)
    clean_times = []
    for t in times:
        if t < fastest * 1.07:
            clean_times.append(t)
    return round(median(clean_times), 3)

"""
Returns how many seconds a normal pit stop costs
"""
def typical_pit_loss(pits):
    pit_times = []
    for p in pits:
        if p["lane_duration"] is not None and p["lane_duration"] < 60:
            pit_times.append(p["lane_duration"])
    if len(pit_times) == 0:
        return 22.0
    return round(median(pit_times), 2)

"""
returns how many laps each tyre usually lasts, like {"MEDIUM": 22.0, "HARD": 31.5}
"""

def tyre_life(stints):
    lengths = {}
    for s in stints:
        if s["compound"] is not None and s["lap_start"] is not None and s["lap_end"] is not None:
            tyre = s["compound"]
            if tyre not in lengths:
                lengths[tyre] = []
            lengths[tyre].append(s["lap_end"] - s["lap_start"] + 1)
    averages = {}
    for tyre in lengths:
        averages[tyre] = round(sum(lengths[tyre]) / len(lengths[tyre]), 1)
    return averages

"""
returns the fraction of weather readings that had rain (0 = never, 1 = always)
"""

def rain_chance(weather):
    if len(weather) == 0:
        return 0
    rainy = 0
    for w in weather:
        if w["rainfall"]:
            rainy = rainy + 1
    return round(rainy / len(weather), 2)

"""
Nabila's way of taking all the crazy race data and trunkating it into smth sim.py can use
returns dict: {"circuit", "laps", "base_lap", "pit_loss", "stint_laps", "rain_chance", "track_temp"}
MAY EXPAND
"""

def get_circuit(session_key):
    session = get(f"sessions?session_key={session_key}")[0]
    laps = get(f"laps?session_key={session_key}")
    pits = get(f"pit?session_key={session_key}")
    stints = get(f"stints?session_key={session_key}")
    weather = get(f"weather?session_key={session_key}")

    profile = {}
    profile["session_key"] = session_key
    profile["circuit"] = session["circuit_short_name"]
    profile["laps"] = count_laps(laps)
    profile["base_lap"] = typical_lap_time(laps)
    profile["pit_loss"] = typical_pit_loss(pits)
    profile["stint_laps"] = tyre_life(stints)
    profile["rain_chance"] = rain_chance(weather)
    return profile

"""
gets the shape of the track (for drawing it on a canvas AABDULLAH LOOK HERE)
by tracking a driver's location

returns list: [[x,y], [x,y]...] a few hundred points. BTW openf1.py provides x, y, and z coordinates, but we're only using x, y
"""
def get_shape_of_track(session_key, lap_number=10):
    laps = get(f"laps?session_key={session_key}")
    best = None
    for lap in laps:
        if lap["lap_duration"] is None or lap["date_start"] is None or lap["lap_number"] < 2:
            continue
        if best is None or lap["lap_duration"] < best["lap_duration"]:
            best = lap
    if best is None:
        return []

    #work out when the lap ended
    start = datetime.fromisoformat(best["date_start"])
    end = start + timedelta(seconds=best["lap_duration"])
    #cut off the timezone part ("+00:00")
    start = start.isoformat()[:19]
    end = end.isoformat()[:19]

    #get every position recorded between those two times
    #(>= and <= instead of > and <, because the API ignored the filter without the = and sent the whole race)
    driver = best["driver_number"]
    points = get(f"location?session_key={session_key}&driver_number={driver}&date>={start}&date<={end}")
    points = sorted(points, key=lambda p: p["date"])
    track = []
    for p in points:
        in_lap = start <= p["date"][:19] <= end
        if in_lap and (p["x"] != 0 or p["y"] != 0):     #0,0 means the car had no signal
            track.append([p["x"], p["y"]])
    return track

    # # get_shape_of_track tests:
    # track = get_shape_of_track(11436) # Abu Dhabi
    # print(len(track)) # -> a few hundred
    # print([0, 0] in track) # -> False



if __name__ == "__main__":
    #test code here
    track = get_shape_of_track(11436) # Abu Dhabi
    print(len(track)) # -> a few hundred
    print([0, 0] in track) # -> False
