import sqlite3   #enable control of an sqlite database 
import csv       #facilitate CSV I/O 
import user, db

DB_FILE="website.db"

def earnMoney(username, place):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    curmoney = c.execute("SELECT money FROM users WHERE user_id = ?", (username,)).fetchone()[0]
    if place < 16:
        c.execute("UPDATE users SET money = ? WHERE user_id = ?", (curmoney + 140000000 - 9000000 * place, username))
    db.commit()
    db.close()
    
def buyCar(username, car, price):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    curmoney = c.execute("SELECT money FROM users WHERE user_id = ?", (username,)).fetchone()[0]
    c.execute("UPDATE users SET money = ? WHERE user_id = ?", (curmoney - price, username))
    # c.execute("INSERT INTO cars (user_id, engine_level, aero_level, chassis_level, reliability_level, pitcrew_level) VALUES (username, 1, 1, 1, 1, 1);")
    # c.execute("INSERT INTO cars (user_id, car_brand, engine_level, aero_level, chassis_level, reliability_level, pitcrew_level) VALUES (username, car, 1, 1, 1, 1, 1);")
    # I feel like we should add the car brand as a column in the cars table considering car_id is an integer only
    # Suggestion approved, changing DB - DSK
    db.commit()
    db.close()

def checkSeason(username):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    next_round = c.execute("SELECT next_round FROM users WHERE user_id = ?", (username,)).fetchone()[0]
    if next_round == 23:
        season = c.execute("SELECT season_year FROM users WHERE user_id = ?", (username,)).fetchone()[0]
        c.execute("UPDATE users SET next_round = ? WHERE user_id = ?", (1, username))
        c.execute("UPDATE users SET season_year = ? WHERE user_id = ?", (season + 1, username))
    db.commit()
    db.close()

def upgradeCar(username, parameter):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    curcar = c.execute("SELECT equipped_car FROM users WHERE user_id = ?;", (username,)).fetchone()[0]
    curlvl = c.execute("SELECT ? FROM cars WHERE car_id = ?;", (parameter, curcar)).fetchone()[0]
    if(curlvl < 5):
        c.execute("UPDATE cars SET ? = ? WHERE user_id = ?;", (parameter, curlvl + 1, username))
    db.commit()
    db.close()

def listCars(username):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    allCars = c.execute("SELECT car_id FROM cars WHERE user_id = ?;", (username,)).fetchall()[0]
    db.close()
    return allCars

def listCarUpgrades(username, car):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    upgrades = c.execute("SELECT * FROM cars WHERE user_id = ?;", (username,)).fetchall()[0]
    for i in range(2, len(upgrades)):
        upgrades[i] += 1;
    db.close()
    return upgrades[3:]

def equippedCar(username):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    equippedCar = c.execute("SELECT equipped_car FROM users WHERE user_id = ?;", (username,)).fetchone()[0]
    db.close()
    return equippedCar
    

# def upgradeEngine(username):
#     db = sqlite3.connect(DB_FILE)
#     c = db.cursor()
#     level = c.execute("SELECT engine_level FROM cars WHERE user_id = ?", (username,)).fetchone()[0]
#     curmoney = c.execute("UPDATE cars SET engine_level = ? WHERE user_id = ?", (level + 1, username))
#     curmoney = c.execute("SELECT money FROM users WHERE user_id = ?", (username,)).fetchone()[0]
#     c.execute("UPDATE users SET money = ? WHERE user_id = ?", (curmoney - 9000000, username))
# 
# def upgradeAero(username):
#     db = sqlite3.connect(DB_FILE)
#     c = db.cursor()
#     level = c.execute("SELECT aero_level FROM cars WHERE user_id = ?", (username,)).fetchone()[0]
#     curmoney = c.execute("UPDATE cars SET aero_level = ? WHERE user_id = ?", (level + 1, username))
#     curmoney = c.execute("SELECT money FROM users WHERE user_id = ?", (username,)).fetchone()[0]
#     c.execute("UPDATE users SET money = ? WHERE user_id = ?", (curmoney - 9000000, username))
# 
# def upgradeChassis(username):
#     db = sqlite3.connect(DB_FILE)
#     c = db.cursor()
#     level = c.execute("SELECT chassis_level FROM cars WHERE user_id = ?", (username,)).fetchone()[0]
#     curmoney = c.execute("UPDATE cars SET chassis_level = ? WHERE user_id = ?", (level + 1, username))
#     curmoney = c.execute("SELECT money FROM users WHERE user_id = ?", (username,)).fetchone()[0]
#     c.execute("UPDATE users SET money = ? WHERE user_id = ?", (curmoney - 9000000, username))
# 
# def upgradeReliability(username):
#     db = sqlite3.connect(DB_FILE)
#     c = db.cursor()
#     level = c.execute("SELECT reliability_level FROM cars WHERE user_id = ?", (username,)).fetchone()[0]
#     curmoney = c.execute("UPDATE cars SET reliability_level = ? WHERE user_id = ?", (level + 1, username))
#     curmoney = c.execute("SELECT money FROM users WHERE user_id = ?", (username,)).fetchone()[0]
#     c.execute("UPDATE users SET money = ? WHERE user_id = ?", (curmoney - 9000000, username))
# 
# def upgradePitcrew(username):
#     db = sqlite3.connect(DB_FILE)
#     c = db.cursor()
#     level = c.execute("SELECT pitcrew_level FROM cars WHERE user_id = ?", (username,)).fetchone()[0]
#     curmoney = c.execute("UPDATE cars SET pitcrew_level = ? WHERE user_id = ?", (level + 1, username))
#     curmoney = c.execute("SELECT money FROM users WHERE user_id = ?", (username,)).fetchone()[0]
#     c.execute("UPDATE users SET money = ? WHERE user_id = ?", (curmoney - 9000000, username))
# 
# def testSeason(username):
#     db = sqlite3.connect(DB_FILE)
#     c = db.cursor()
#     season = c.execute("SELECT season_year FROM users WHERE user_id = ?", (username,)).fetchone()[0]
    
