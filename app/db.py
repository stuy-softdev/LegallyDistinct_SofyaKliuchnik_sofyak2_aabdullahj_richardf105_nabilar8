import sqlite3   #enable control of an sqlite database
import csv       #facilitate CSV I/O
import user
from werkzeug.security import generate_password_hash, check_password_hash

DB_FILE="website.db"

db = sqlite3.connect(DB_FILE) #open if file exists, otherwise create
c = db.cursor()               #facilitate db ops -- you will use cursor to trigger db events
c.execute("CREATE TABLE IF NOT EXISTS users (user_id TEXT PRIMARY KEY, password_hash TEXT, money INTEGER, season_year INTEGER, next_round INTEGER, season_points INTEGER, equipped_car INTEGER);")
c.execute("CREATE TABLE IF NOT EXISTS cars (car_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT, brand TEXT, engine_level INTEGER, aero_level INTEGER, chassis_level INTEGER, reliability_level INTEGER, pitcrew_level INTEGER, FOREIGN KEY(user_id) REFERENCES users(user_id));")
# c.execute("CREATE TABLE IF NOT EXISTS cars (car_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT, car_brand TEXT, engine_level INTEGER, aero_level INTEGER, chassis_level INTEGER, reliability_level INTEGER, pitcrew_level INTEGER, FOREIGN KEY(user_id) REFERENCES users(user_id));")
c.execute("CREATE TABLE IF NOT EXISTS results (result_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id, season_year INTEGER, round INTEGER, finish_position INTEGER, total_time INTEGER, prize_money INTEGER, FOREIGN KEY(user_id) REFERENCES users(user_id));")
c.execute("CREATE TABLE IF NOT EXISTS api_cache (driver_number INTEGER, speed INTEGER, lap_duration INTEGER);")
c.execute("INSERT OR IGNORE INTO users (user_id, password_hash, money, season_year, next_round) VALUES(?, ?, ?, ?, ?);", ("anniejumpcannon", generate_password_hash("Betelgeuse"), 900000000000, 2024, 1))
c.execute("INSERT INTO cars (user_id, brand, engine_level, aero_level, chassis_level, reliability_level, pitcrew_level) SELECT ?, 'cadillac', 1, 1, 1, 1, 1 WHERE NOT EXISTS (SELECT 1 FROM cars WHERE user_id = ?);", ("anniejumpcannon", "anniejumpcannon"))    

db.commit()
db.close() 
