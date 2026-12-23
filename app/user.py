import sqlite3   #enable control of an sqlite database
import csv       #facilitate CSV I/O
from werkzeug.security import generate_password_hash, check_password_hash

DB_FILE="website.db"


"""
helper function for signup and login functions: Checks if a given handle exists in the system.
->
Returns record (row) information for the handle as a tuple
or None (if handle does not exist in table).
"""
def checkHandle(handle: str):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    records = c.execute("SELECT * FROM users WHERE user_id = ?;", (handle,)) # refer to QaF for discussion about passing all parameters in tuples
    result = records.fetchone() # convention? in case there is more than one result... which we know is impossible
    # print(result)
    db.close()
    return result
# # checkHandle Test Cases:
# addUser("smo70", "password")
# checkHandle("smo70") # -> ('smo70', 'password', '1')
# checkHandle("I don't exist!") # -> None

"""
function for signup: checks handle occupancy + adds new user if vacancy

returns error msg or empty string
"""
def addUser(handle: str, password: str):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    ids = "" # on creation, user has not edited any stories

    if checkHandle(handle):
        print("username in use!")
        db.close()
        return "ERROR: username in use!"
    else:
        c.execute("INSERT INTO users (user_id, password_hash, money, season_year, next_round) VALUES(?, ?, ?, ?, ?);",(handle, generate_password_hash(password), 9000000, 2024, 1))
        c.execute("INSERT INTO cars (user_id, brand, engine_level, aero_level, chassis_level, reliability_level, pitcrew_level) VALUES(?, 'cadillac', 1, 1, 1, 1, 1);", (handle,))
>>>>>>> 1885a07cd7cd949046417d746433768a93a7848c5f34bab47dfbb2feceec2db3
        db.commit()
        db.close()
        print("new user created")
        return "" # no error msg, add user successful
# # addUser Test Cases (run x2; 2nd time checks record has been commited to website.db):
# addUser("newUser", "user's password") # -> new user created -(x2)> username in use!
# addUser("newUser", "user's password") # -> username in use!
"""
delete account: checks that handle and its password exist in db, then removes record

returns record
"""
def deleteUser(handle: str, password: str):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    result = checkHandle(handle)
    #print(result)
    if result and check_password_hash(result[1], password): # exists and password match
        c.execute("DELETE FROM cars WHERE user_id = ?;", (handle,))
        c.execute("DELETE FROM results WHERE user_id = ?;", (handle,))
        c.execute("DELETE FROM users WHERE user_id = ?;", (handle,))
        db.commit()
        db.close()
        print("deletion completed")
    else:
        print("deletion failed. handle and/or password does not match.")
        db.close()
    return result
# # deleteUser Test Cases (run x2 for the same reason as addUser)
# deleteUser("newUser", "not user's password") # -> deletion failed. handle and/or password does not match.
# deleteUser("newUser", "user's password") # -> deletion completed -(x2)> deletion failed. handle and/or password does not match.
# deleteUser("newUser", "man idk") # -> deletion failed. handle and/or password does not match.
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
#
# # checkUserLogin Test Cases
# addUser("smo70", "password")
# deleteUser("newUser", "user's password")
# print(checkUserLogin("smo70", "password")) # -> True
# print(checkUserLogin("newUser", "user's password")) # -> False

def get_money(identifier: str):
    db = sqlite3.connect(DB_FILE) #open if file exists, otherwise create
    c = db.cursor()               #facilitate db ops -- you will use cursor to trigger db events
    wealth = c.execute("SELECT money FROM users WHERE user_id = ?;", (identifier,)).fetchone()
    db.close()
    return wealth

def get_season_year(identifier: str):
    db = sqlite3.connect(DB_FILE) #open if file exists, otherwise create
    c = db.cursor()               #facilitate db ops -- you will use cursor to trigger db events
    year = c.execute("SELECT season_year FROM users WHERE user_id = ?;", (identifier,)).fetchone()
    db.close()
    return year

def get_cars(identifier: str):
    db = sqlite3.connect(DB_FILE) #open if file exists, otherwise create
    c = db.cursor()               #facilitate db ops -- you will use cursor to trigger db events
    owned_cars = c.execute("SELECT car_id FROM cars WHERE user_id = ?;", (identifier,)).fetchall()
    owned = [item[0] for item in owned_cars]
    db.close()
    return owned

def get_prices():
    prices = {"alpine": 20000000, "astonmarton": 8000000,
            "audi": 14000000, "ferrari": 32000000,
            "haas": 17000000, "mclaren": 26000000,
            "mercedes": 35000000, "racingbull": 23000000,
            "redbull": 29000000, "william": 11000000}
    return prices

def get_owned(identifier: str):
    db = sqlite3.connect(DB_FILE) #open if file exists, otherwise create
    c = db.cursor()               #facilitate db ops -- you will use cursor to trigger db events
    owned_cars = c.execute("SELECT brand FROM cars WHERE user_id = ?;", (identifier,)).fetchall()
    owned = [item[0].strip('''/'"''') for item in owned_cars]
    db.close()
    return owned

"""
FOR TESTING PURPOSES ONLY
allows devo to see the first ten records in the user table via CLI
"""
def allUsers():
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    records = c.execute("SELECT * FROM users LIMIT 10;")
    result = records.fetchall() # -> [record1, record2, ...]
    for row in result:
        print(row)
    return result
# allUsers()
