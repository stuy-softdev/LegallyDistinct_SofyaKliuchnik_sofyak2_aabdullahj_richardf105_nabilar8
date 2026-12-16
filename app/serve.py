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
    return render_template("home.html")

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

if __name__ == "__main__":
    app.debug = True
    app.run()
