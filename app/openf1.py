import urllib.request
import json

URL = "https://api.openf1.org/v1/"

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

races = peek("sessions", f"year={year}&session_name=Race")
for r in races:
    print(r["session_key"], r["country_name"], r["circuit_short_name"], r["date_start"])


#get the driver's current track position
def getPos(driver):
    x = peek("x", "session_key" + str(key), + "&driver_number=" + str(num))
    y = peek("y", "session_key" + str(key), + "&driver_number=" + str(num))
    return x, y
