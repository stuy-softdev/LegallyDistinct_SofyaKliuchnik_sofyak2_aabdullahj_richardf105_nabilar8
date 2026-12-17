import sqlite3   #enable control of an sqlite database
import csv       #facilitate CSV I/O
import user
from flask import session
from flask import request
from flask import redirect
from flask import url_for
from flask import render_template

"""
helper for redirecting based on user's logged-in status
index, login/signup: if logged-in, tells to redirect to profile
profile, story: if NOT logged-in, tells to redirect to index

called as "if checkSession(True/False): return redirect(url_for(checkSession(True/False)))"
"""
def checkSession(restricted: bool): # restricted = True, if page is restricted to logged-in users only
    loggedin = 'username' in session
    if restricted and not loggedin: return 'login'
    if not restricted and loggedin: return 'index'
    else: return None

def login():
    direction = checkSession(False)
    if direction: return redirect(url_for(direction))
    error = request.args.get("msg", "")
    print(error)
    return render_template('signup.html', page="login", error=error)

def signup():
    direction = checkSession(False)
    if direction: return redirect(url_for(direction))
    error = request.args.get("msg", "")
    return render_template('signup.html', page="signup", error=error)

def logout():
    session.clear()
    return redirect(url_for("login"))

"""
login: checks handle and password exist in system

returns error msg or empty string
"""
def checkUserLogin(handle: str, password: str):
    result = checkHandle(handle)
    if result and check_password_hash(result[1], password):
        return "" # no error msg, username/password matched
    elif result:
        return "Your password did not match the username in use. Please try again"
    else:
        return "The username inputted does not exist in our database. Please try another or sign up."

def auth():
    page = "login"
    greet = "you timed out"
    try:
        username = request.form['username']
        password = request.form['password'] # case-specific
        page = request.form['page']
        if page == "login":
            msg = checkUserLogin(username, password)
            if (len(msg) == 0): # empty string means user matched in db
                session["username"] = username
                return redirect(url_for("index"))
            return redirect(url_for("login", msg=msg))
        elif page == "signup":
            if(len(session["username"]) > 3 and len(session["password"]) > 5):
                msg = user.addUser(username, password) # user.addUser is user.py function
                if (len(msg) == 0): # empty string means new record added successfully
                    session["username"] = username
                    return redirect(url_for("index"))
            elif(not (len(session["username"]) > 3 and len(session["password"]) > 5)):
                return "The username or password inputted is too short! Please ammend."
            return redirect(url_for("signup", msg=msg))
    except Exception as e:
        print(e)
    print(f"returning to root, {page}")
    return redirect(url_for(page, msg="Error. Enter a valid username or password"))
