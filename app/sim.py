import json
import openf1
from datetime import datetime

"""
how it works:
every car gets a list called times. times[5] = how many seconds into the race they finished lap 5
the real drivers' lists come from openf1 (load_race), the player's list is made up by us (simulate)
whoever has the smallest number at a lap is winning. thats it

all test cases are under their function, to run them put them in if __main__ at the bottom
"""

RACE_SECONDS = 90   #how long the race takes to watch
SCREEN_LAPS = 8     #how many times the leader goes around the drawing (doesn't change who wins)

#our picture names -> what openf1 calls the teams
TEAMS = {
    "alpine": "Alpine", "astonmarton": "Aston Martin", "audi": "Audi",
    "cadillac": "Cadillac", "ferrari": "Ferrari", "haas": "Haas F1 Team",
    "mclaren": "McLaren", "mercedes": "Mercedes", "racingbull": "Racing Bulls",
    "redbull": "Red Bull Racing", "william": "Williams",
}

#CHANGE THESE IF THE GAME IS TOO EASY OR TOO HARD
TYRE_SPEED = {"SOFT": -0.5, "MEDIUM": -0.1, "HARD": 0.25}   #seconds per lap, negative = faster
TYRE_LIFE = {"SOFT": 0.25, "MEDIUM": 0.36, "HARD": 0.5}     #how much of the race they last
NORMAL_TYRES = 0.75     #what tyres cost a normal driver per lap
UPGRADE_SPEED = 0.07    #seconds per lap for each engine, aero or chassis level


"""
PART 1: THE REAL DRIVERS
"""

"""
turns "2026-12-06T13:03:31.436000+00:00" into a plain number of seconds
"""
def to_seconds(date):
    return datetime.fromisoformat(date).timestamp()

"""
makes the times list for one driver
if openf1 is missing a lap, we guess it was a normal one
"""
def get_times(laps, driver, race_start, total, base_lap):
    starts = {}
    durations = {}
    for lap in laps:
        if lap["driver_number"] == driver and lap["date_start"] is not None:
            starts[lap["lap_number"]] = to_seconds(lap["date_start"]) - race_start
            durations[lap["lap_number"]] = lap["lap_duration"]

    times = [0]
    for n in range(1, total + 1):
        time = times[n - 1] + base_lap      #the guess
        if n + 1 in starts and starts[n + 1] > times[n - 1]:
            time = starts[n + 1]            #you finish lap 5 when you start lap 6
        elif n in starts and durations[n] is not None:
            time = starts[n] + durations[n]
        times.append(time)
    return times

"""
returns which tyre a driver had on every lap, like [None, "SOFT", "SOFT", "HARD"]
"""
def get_tyres(stints, driver, total):
    tyres = [None] * (total + 1)
    for s in stints:
        if s["driver_number"] == driver and s["lap_start"] is not None and s["lap_end"] is not None:
            for n in range(s["lap_start"], s["lap_end"] + 1):
                if n <= total:
                    tyres[n] = s["compound"]
    return tyres

"""
returns how long each lap took for the driver in the middle of the pack
if it rained or there was a safety car, this goes up, so the player slows down too
"""
def get_normal_laps(drivers, total):
    normal = [0]
    for n in range(1, total + 1):
        lap_times = []
        for d in drivers:
            if is_racing(d, n):
                lap_times.append(d["times"][n] - d["times"][n - 1])
        normal.append(openf1.median(lap_times))
    return normal

"""
returns False if they already retired by this lap
"""
def is_racing(driver, lap):
    return driver["out"] is None or lap <= driver["out"]
# # is_racing tests:
# print(is_racing({"out": None}, 50)) # -> True
# print(is_racing({"out": 36}, 50)) # -> False

"""
puts the whole real race into one dictionary
"""
def load_race(session_key):
    circuit = openf1.get_circuit(session_key)
    laps = openf1.get(f"laps?session_key={session_key}")
    stints = openf1.get(f"stints?session_key={session_key}")
    people = openf1.get(f"drivers?session_key={session_key}")
    results = openf1.get(f"session_result?session_key={session_key}")

    #how long the race was, and what lap people retired on
    total = 0
    out = {}
    for r in results:
        laps_done = r["number_of_laps"] or 0
        if laps_done > total:
            total = laps_done
        if r["dnf"] or r["dns"]:
            out[r["driver_number"]] = laps_done

    #the race starts when the first person starts lap 1
    starts = []
    for lap in laps:
        if lap["lap_number"] == 1 and lap["date_start"] is not None:
            starts.append(to_seconds(lap["date_start"]))
    race_start = min(starts)

    drivers = []
    for p in people:
        number = p["driver_number"]
        d = {}
        d["code"] = p["name_acronym"]
        d["team"] = p["team_name"]
        d["colour"] = "#" + p["team_colour"]
        d["out"] = out.get(number)      #None if they finished
        d["times"] = get_times(laps, number, race_start, total, circuit["base_lap"])
        d["tyres"] = get_tyres(stints, number, total)
        drivers.append(d)

    race = {}
    race["circuit"] = circuit["circuit"]
    race["total"] = total
    race["base_lap"] = circuit["base_lap"]
    race["pit_loss"] = circuit["pit_loss"]
    race["track"] = openf1.get_shape_of_track(session_key)
    race["drivers"] = drivers
    race["normal"] = get_normal_laps(drivers, total)
    race["moments"] = [total // 4, total // 2, total * 3 // 4]      #laps where the player decides something
    race["slow"] = []       #True on laps where everyone was slow, usually a safety car
    for lap_time in race["normal"]:
        race["slow"].append(lap_time > race["base_lap"] * 1.2)
    return race
# # load_race tests:
# race = load_race(11436) # Abu Dhabi
# print(race["total"]) # -> 58
# print(race["moments"]) # -> [14, 29, 43]


"""
PART 2: THE PLAYER
"""

"""
returns how many seconds per lap a team is slower than the middle of the pack (negative = faster)
skips pit stops, safety cars and crashes
"""
def team_pace(race, team):
    gaps = []
    for d in race["drivers"]:
        if d["team"] == TEAMS[team]:
            for n in range(2, race["total"] + 1):
                gap = d["times"][n] - d["times"][n - 1] - race["normal"][n]
                #a gap over 4 seconds means something weird happened, like a pit stop
                if is_racing(d, n) and not race["slow"][n] and abs(gap) < 4:
                    gaps.append(gap)
    if len(gaps) == 0:
        return 1        #both cars crashed right away, so just guess
    return sum(gaps) / len(gaps)

"""
returns how many laps a tyre is good for in this race
"""
def tyre_laps(race, tyre):
    return round(race["total"] * TYRE_LIFE[tyre])

"""
returns how many seconds the tyres cost you this lap. worn = how many laps old they are
"""
def tyre_time(race, tyre, worn):
    life = tyre_laps(race, tyre)
    time = TYRE_SPEED[tyre] + worn / life
    if worn > life:
        time += (worn - life) * 0.2     #they get bad really fast after this
    return min(time, 4)

"""
runs the player's race and stops when it gets to a decision they didn't make yet
levels looks like {"engine": 1, "aero": 1, "chassis": 1, "reliability": 1, "pitcrew": 1}
choices is what they picked so far, like ["PUSH", "HARD"]
returns a dict: {"times", "tyres", "lap", "worn", "done"}
"""
def simulate(race, team, levels, start_tyre, choices):
    upgrades = (levels["engine"] + levels["aero"] + levels["chassis"] - 3) * UPGRADE_SPEED
    pace = team_pace(race, team) - upgrades
    pit_loss = race["pit_loss"] - levels["pitcrew"] * 0.5 + 0.5
    push_wear = 1.75 - levels["reliability"] * 0.05

    #you start with your team's better driver
    first_laps = []
    for d in race["drivers"]:
        if d["team"] == TEAMS[team]:
            first_laps.append(d["times"][1])

    times = [0, min(first_laps) + 0.3]
    tyres = [None, start_tyre]
    tyre = start_tyre
    worn = 1
    mode = "NORMAL"

    for n in range(2, race["total"] + 1):
        lap_time = race["normal"][n] + pace

        #decisions happen at the end of the lap before this one
        if n - 1 in race["moments"]:
            number = race["moments"].index(n - 1)
            if number == len(choices):
                return {"times": times, "tyres": tyres, "lap": n - 1, "worn": worn, "done": False}
            if choices[number] in TYRE_SPEED:       #they picked a tyre, so its a pit stop
                tyre = choices[number]
                worn = 0
                mode = "NORMAL"
                lap_time += pit_loss
            else:
                mode = choices[number]

        lap_time += tyre_time(race, tyre, worn) - NORMAL_TYRES
        if mode == "PUSH":
            lap_time -= 0.45
            worn += push_wear
        elif mode == "SAVE":
            lap_time += 0.25
            worn += 0.6
        else:
            worn += 1
        time = times[n - 1] + lap_time

        #everyone bunches up behind a safety car, so you catch up to the leader a bit
        if race["slow"][n]:
            leader = get_leader_time(race, n)
            if time > leader:
                time = leader + (time - leader) * 0.7

        times.append(time)
        tyres.append(tyre)
    return {"times": times, "tyres": tyres, "lap": race["total"], "worn": worn, "done": True}

"""
returns the time of the real driver who was winning at the end of a lap
"""
def get_leader_time(race, lap):
    times = []
    for d in race["drivers"]:
        if is_racing(d, lap):
            times.append(d["times"][lap])
    return min(times)

"""
returns what place the player is in at the end of a lap
"""
def get_position(race, times, lap):
    place = 1
    for d in race["drivers"]:
        if is_racing(d, lap) and d["times"][lap] < times[lap]:
            place += 1
    return place
# # get_position tests:
# race = {"drivers": [{"times": [0, 90], "out": None}, {"times": [0, 95], "out": None}, {"times": [0, 80], "out": 0}]}
# print(get_position(race, [0, 92], 1)) # -> 2 (the 80 doesn't count because they crashed)


"""
PART 3: STUFF THE PAGE NEEDS (AABDULLAH LOOK HERE)
"""

"""
returns the 3 tyres you can start on
"""
def start_options(race):
    options = []
    for tyre in TYRE_SPEED:
        options.append({"id": tyre, "label": tyre.capitalize(), "hint": f"lasts about {tyre_laps(race, tyre)} laps"})
    return options

"""
returns the question to ask the player: {"number", "title", "text", "options"}
send back the "id" of whatever they click
"""
def get_moment(race, player):
    lap = player["lap"]
    number = race["moments"].index(lap) + 1
    place = get_position(race, player["times"], lap)
    tyre = player["tyres"][lap]
    left = round(tyre_laps(race, tyre) - player["worn"])

    text = f"You're P{place} with {race['total'] - lap} laps to go. "
    if left > 0:
        text += f"Your {tyre.lower()} tyres have about {left} good laps left. "
    else:
        text += f"Your {tyre.lower()} tyres are dead. "
    text += f"A pit stop costs about {round(race['pit_loss'])} seconds."

    options = []
    for o in start_options(race):
        options.append({"id": o["id"], "label": "Pit for " + o["label"].lower() + "s", "hint": o["hint"]})
    options.append({"id": "PUSH", "label": "Stay out and push", "hint": "faster, but kills your tyres"})
    options.append({"id": "SAVE", "label": "Stay out and save tyres", "hint": "slower, but they last longer"})
    return {"number": number, "title": f"Decision {number}", "text": text, "options": options}

"""
checks that what they sent back was really one of the options
"""
def is_option(options, pick):
    for o in options:
        if o["id"] == pick:
            return True
    return False

"""
returns everything needed to draw the race so far
player is what simulate() returned, or None if they didn't pick starting tyres yet
only has laps up to the next decision so you can't see the future
"""
def make_page_data(race, team, player):
    lap = 0
    if player is not None:
        lap = player["lap"]

    cars = []
    for d in race["drivers"]:
        car = {"code": d["code"], "team": d["team"], "colour": d["colour"], "you": False, "out": None}
        car["times"] = d["times"][:lap + 1]
        car["tyres"] = d["tyres"][:lap + 1]
        if not is_racing(d, lap):
            car["out"] = d["out"]
        cars.append(car)

    you = {"code": "YOU", "team": TEAMS[team], "colour": "#ffd400", "you": True, "out": None, "times": [0], "tyres": [None]}
    if player is not None:
        you["times"] = player["times"]
        you["tyres"] = player["tyres"]
    cars.append(you)

    data = {}
    data["circuit"] = race["circuit"]
    data["track"] = race["track"]
    data["total"] = race["total"]
    data["base_lap"] = race["base_lap"]
    data["lap"] = lap
    data["slow"] = race["slow"][:lap + 1]
    data["cars"] = cars
    data["race_seconds"] = RACE_SECONDS
    data["screen_laps"] = SCREEN_LAPS
    return data


if __name__ == "__main__":
    #plays one race in an audi and saves it to a file for aabdullah
    race = load_race(11436) # Abu Dhabi
    print(race["total"], race["moments"]) # -> 58 [14, 29, 43]
    for team in TEAMS:
        print(team, round(team_pace(race, team), 2)) # -> negative = fast, positive = slow

    levels = {"engine": 1, "aero": 1, "chassis": 1, "reliability": 1, "pitcrew": 1}
    player = simulate(race, "audi", levels, "MEDIUM", ["SAVE", "MEDIUM", "SAVE"])
    print("finished P", get_position(race, player["times"], race["total"]))

    data = make_page_data(race, "audi", player)
    print(len(data["cars"])) # -> 23 (22 drivers + you)
    file = open("sample_race.json", "w")
    file.write(json.dumps(data))
    file.close()
