import sqlite3   #enable control of an sqlite database 
import csv       #facilitate CSV I/O 
import user, db

DB_FILE="website.db"

def earnMoney(username, place):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    curmoney = c.execute("SELECT money FROM users WHERE user_id = ?", (username,)).fetchone()[0]
    c.execute("UPDATE users SET money = ? WHERE user_id = ?", (curmoney + 140000000- 9000000 * place, username))
    




