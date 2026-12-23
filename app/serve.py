from flask import Flask             #facilitate flask webserving
from flask import render_template   #facilitate jinja templating
from flask import session
from flask import request
from flask import url_for
from flask import redirect

import auth
import db
import game
import openf1
import sim
import user
import upgrades
import sound

app = Flask(__name__)
app.secret_key = "Legally Distinct"

#log out anyone whose account isn't in the database anymore (like after website.db gets deleted)
@app.before_request
def check_account():
    if "username" in session and user.checkHandle(session["username"]) is None:
        session.clear()

#gives every page the player's money for the top bar
@app.context_processor
def add_money():
    if "username" in session:
        return {"money": user.get_money(session["username"])[0]}
    return {}

@app.route("/")
def index():
    if "username" not in session:
        return redirect(url_for("login"))
    username = session["username"]
    return render_template("home.html", owned=user.get_owned(username), prices=user.get_prices(), equipped=game.equippedBrand(username))

@app.route("/faq")
def faq():
    return render_template("faq.html")

@app.route("/auth", methods=["POST"])
def authenticate():
    return auth.auth()

@app.route("/login")
def login():
    return auth.login()

@app.route("/logout")
def logout():
    return auth.logout()

@app.route("/signup")
def signup():
    return auth.signup()

@app.route("/profile")
def profile():
    direction = auth.checkSession(True)
    if direction:
        return redirect(url_for(direction))
    return f"Hello {session['username']}!"

#runs the player's race up to their next decision
#the choices they made so far are saved in the session, like ["MEDIUM", "PUSH", "HARD"]. the first one is the starting tyres
def current_race():
    username = session["username"]
    team = game.equippedBrand(username)
    nxt = game.listCarUpgrades(username, game.equippedCar(username))
    levels = {"engine": nxt[0] - 1, "aero": nxt[1] - 1, "chassis": nxt[2] - 1, "reliability": nxt[3] - 1, "pitcrew": nxt[4] - 1}
    picks = session.get("picks", [])

    race = sim.load_race(openf1.get_races(2026)[game.getRound(username) - 1]["session_key"])
    if len(picks) == 0:
        player = None
        moment = {"number": 0, "title": "Starting tyres", "text": "Pick the tyres you start on.", "options": sim.start_options(race)}
    else:
        player = sim.simulate(race, team, levels, picks[0], picks[1:])
        moment = None
        if not player["done"]:
            moment = sim.get_moment(race, player)

    data = sim.make_page_data(race, team, player)
    data["from_lap"] = 0        #the lap to start playing from, so it doesn't replay the whole race
    if len(picks) > 1:
        data["from_lap"] = race["moments"][len(picks) - 2]
    return race, player, moment, data

@app.route("/game", methods=["GET", "POST"])
def play():
    direction = auth.checkSession(True)
    if direction:
        return redirect(url_for(direction))
    race, player, moment, data = current_race()

    if request.method == "POST":
        pick = request.form.get("pick")
        #check the number too, so double clicking doesn't answer the next decision by accident
        if moment and request.form.get("number") == str(moment["number"]) and sim.is_option(moment["options"], pick):
            session["picks"] = session.get("picks", []) + [pick]
        return redirect(url_for("play"))

    page = {"race": data, "moment": moment}
    if player and player["done"]:
        page["prize"] = game.prizeMoney(sim.get_position(race, player["times"], race["total"]))
    return render_template("game.html", **page)

@app.route("/next-race", methods=["POST"])
def next_race():
    direction = auth.checkSession(True)
    if direction:
        return redirect(url_for(direction))
    race, player, moment, data = current_race()
    if player and player["done"]:       #so you can't collect twice or before you finish
        game.earnMoney(session["username"], sim.get_position(race, player["times"], race["total"]))
        game.nextRound(session["username"])
        session.pop("picks")
    return redirect(url_for("play"))

@app.route("/shop")
def shop():
    direction = auth.checkSession(True)
    if direction:
        return redirect(url_for(direction))
    username = session["username"]
    equip=game.equippedBrand(username)
    cursound = sound.getSound()
    return render_template("shop.html", sound=cursound, upgrades=game.listCarUpgrades(username, game.equippedCar(username)), equipped=equip, prices=upgrades.upgrade_cost(game.listCarUpgrades(session["username"], equip)))

@app.route("/upgrade", methods=["POST"])
def upgrade():
    direction = auth.checkSession(True)
    if direction:
        return redirect(url_for(direction))
    game.upgradeCar(session["username"], request.form.get("part"))
    return redirect(url_for("shop"))

@app.route("/buy", methods=["POST"])
def buy():
    direction = auth.checkSession(True)
    if direction:
        return redirect(url_for(direction))
    car = request.form.get("car")
    prices = user.get_prices()
    if car in prices and car not in user.get_owned(session["username"]):
        game.buyCar(session["username"], car, prices[car])
    return redirect(url_for("index"))

@app.route("/equip", methods=["POST"])
def equip():
    direction = auth.checkSession(True)
    if direction:
        return redirect(url_for(direction))
    if "picks" not in session:      #no swapping cars in the middle of a race
        game.equipCar(session["username"], request.form.get("car"))
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.debug = True
    app.run()
