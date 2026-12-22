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

app = Flask(__name__)
app.secret_key = "Legally Distinct"

@app.route("/")
def index():
    if "username" not in session:
        return redirect(url_for("login"))
    # owned = user.get_owned(session['username'])
    return render_template("home.html", prices = user.get_prices())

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

@app.route("/game")
def race():  
    direction = auth.checkSession(True)
    if direction:
        return redirect(url_for(direction))
    session_key = openf1.get_races(2024)[0]["session_key"]  # first race of 2024 for now
    track = openf1.get_shape_of_track(session_key)
    return render_template("game.html", track=track)

@app.route("/shop")
def shop():
    direction = auth.checkSession(True)
    if direction:
        return redirect(url_for(direction))
    return render_template("shop.html", upgrades=game.listCarUpgrades(session['username'], game.equippedCar(session['username'])))

if __name__ == "__main__":
    app.debug = True
    app.run()
