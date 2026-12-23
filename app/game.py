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
    if curmoney >= price:
        c.execute("UPDATE users SET money = ? WHERE user_id = ?", (curmoney - price, username))
        c.execute("INSERT INTO cars (user_id, brand, engine_level, aero_level, chassis_level, reliability_level, pitcrew_level) VALUES (?, ?, 1, 1, 1, 1, 1);", (username, car))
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

UPGRADE_PRICE = 9000000
MAX_LEVEL = 10
PARTS = ["engine_level", "aero_level", "chassis_level", "reliability_level", "pitcrew_level"]

def upgradeCar(username, part):
    if part not in PARTS:       #column names can't be a ?, so only allow the real ones
        return
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    curcar = equippedCar(username)
    curmoney = c.execute("SELECT money FROM users WHERE user_id = ?;", (username,)).fetchone()[0]
    curlvl = c.execute(f"SELECT {part} FROM cars WHERE car_id = ?;", (curcar,)).fetchone()[0]
    if curlvl < MAX_LEVEL and curmoney >= UPGRADE_PRICE:
        c.execute(f"UPDATE cars SET {part} = ? WHERE car_id = ?;", (curlvl + 1, curcar))
        c.execute("UPDATE users SET money = ? WHERE user_id = ?;", (curmoney - UPGRADE_PRICE, username))
    db.commit()
    db.close()

def listCars(username):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    allCars = c.execute("SELECT car_id FROM cars WHERE user_id = ?;", (username,)).fetchall()[0]
    db.close()
    return allCars

#returns the NEXT level of each part, same order as PARTS
def listCarUpgrades(username, car):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    upgrades = list(c.execute("SELECT * FROM cars WHERE user_id = ?;", (username,)).fetchall()[0])
    for i in range(3, len(upgrades)):
        upgrades[i] += 1;
    levels = c.execute("SELECT * FROM cars WHERE car_id = ?;", (car,)).fetchone()[3:]
    db.close()
    return [level + 1 for level in levels]

def equippedCar(username):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    equippedCar = c.execute("SELECT equipped_car FROM users WHERE user_id = ?;", (username,)).fetchone()[0]
    if equippedCar is None:     #they never picked one, so use their first car (the cadillac)
        equippedCar = c.execute("SELECT car_id FROM cars WHERE user_id = ?;", (username,)).fetchone()[0]
    db.close()
    return equippedCar

#returns the picture name of the equipped car, like "cadillac"
def equippedBrand(username):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    brand = c.execute("SELECT brand FROM cars WHERE car_id = ?;", (equippedCar(username),)).fetchone()[0]
    db.close()
    return brand.strip("'")

def equipCar(username, brand):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    for car_id, name in c.execute("SELECT car_id, brand FROM cars WHERE user_id = ?;", (username,)).fetchall():
        if name.strip("'") == brand:
            c.execute("UPDATE users SET equipped_car = ? WHERE user_id = ?;", (car_id, username))
    db.commit()
    db.close()

def getRound(username):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    next_round = c.execute("SELECT next_round FROM users WHERE user_id = ?;", (username,)).fetchone()[0]
    db.close()
    return next_round

def nextRound(username):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    c.execute("UPDATE users SET next_round = next_round + 1 WHERE user_id = ?;", (username,))
    db.commit()
    db.close()
    checkSeason(username)

#same formula as earnMoney
def prizeMoney(place):
    if place < 16:
        return 140000000 - 9000000 * place
    return 0
