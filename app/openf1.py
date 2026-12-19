import urllib.request
import json

if __name__ == "__main__":
    #test code here
    url = "https://api.openf1.org/v1/sessions?year=2025&session_name=Race"
    response = urllib.request.urlopen(url)   # visit the URL
    data = json.loads(response.read())       # turn the text into Python stuff
    #now the data is just a normal python list
    print(len[data])
    print(data[0])
    print(data[0]["circuit_short_name"])
