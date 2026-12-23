# upgrade costs + how fast the player's car is
# levels looks like {"engine": 2, "aero": 0, "chassis": 1, "pit_crew": 0}


base_costs = {"engine": 1000, "aero": 800, "chassis": 600, "pit_crew": 300}
growth = {"engine": 1.6, "aero": 1.5, "chassis": 1.4, "pit_crew": 1.3}
kinds = ["engine", "aero", "chassis", "pit_crew"]

# price of the next level, None if its already maxed out (level 5)
def upgrade_cost(listofupgrades):
    cont = 0
    for i in listofupgrades:
        if i >= 5:
            return None
        cost = base_costs[kinds[cont]] * growth[kinds[cont]] ** i
        cont += 1
    return round(cost / 10) * 10


# player's lap time in seconds, base_lap is their team's average lap
def player_lap_time(base_lap, levels):
    lap = base_lap
    lap -= levels["engine"] * 0.15
    lap -= levels["aero"] * 0.12
    lap -= levels["chassis"] * 0.08
    return lap


# seconds lost in one pit stop
def player_pit_time(levels):
    return 22 - levels["pit_crew"] * 0.8


# speed to show on the page
def speed_kmh(track_km, lap_time):
    return round(track_km / lap_time * 3600)


# how many laps a car has done, 12.5 = halfway through lap 13
# screen_time goes from 0 to 90, winner_total is the winner's whole race in seconds
def laps_done(lap_times, screen_time, winner_total):
    time_left = screen_time / 90 * winner_total
    laps = 0
    for lap in lap_times:
        if time_left < lap:
            return round(laps + time_left / lap, 3)
        time_left -= lap
        laps += 1
    return laps
