import urllib.request
import urllib.error
import json
import sqlite3

BASE = "https://freesound.org/apiv2/sounds"
url = "/415083/?token=fYAZnR1GuujSxofvZfYaNyVsULpV3FgkKtKcPXVT"

def getSound(): #gets the Sound and returns valid src for <audio> html tag
    try:
        response = urllib.request.urlopen(BASE + url)
    except urllib.error.HTTPError as e:
        if e.code == 404: 
            return "ERROR"
    return json.load(response)["previews"]["preview-hq-mp3"]
    
print(getSound())

"""
function play() {
  var audio = new Audio('sound.getSound()');
  audio.play();
} 
Function for playing audio javascript.
"""
