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
    return "hi"

app.run()