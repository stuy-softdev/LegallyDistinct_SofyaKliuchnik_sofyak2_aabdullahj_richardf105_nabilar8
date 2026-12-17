# Project 1: ArRESTed Development  
## TPNG: Legally Distinct  
## PM: Sofya Kliuchnik  
## Devos: Nabila Rahman, Aabdullah Jaami, Richard Feng  
## Formula 0  
## TARGET SHIP DATE: 2026-12-23  

| Name      | Email                       | Primary Role      | Secondary Role |
|-----------|-----------------------------|-------------------|----------------|
| Sofya     | sofyak2@nycstudents.net     | Project Manager   | Game Logic     |
| Nabila    | nabilar8@nycstudents.net    | Simulator Man     | API Manager    |
| Aabdullah | aabdullahj@nycstudents.net  | Front-End         | Debugging      |
| Richard   | richardf105@nycstudents.net | Database Manager  | API Assistant  |

# Summary:  
“Formula 0 Racing” is a legally distinct, browser-based Formula 1 team principal simulator. The progression of the game is that you start with a really slow car, and you plan each race’s tire and pit strategy using real circuit data and weather data, and you spend your winnings from each race upgrading the car until you can beat everyone consistently.  

# Target Users:  
- F1 enthusiasts who love the strategy side  
- Ferrari who needs to get better strategy  
- People interested in F1  
- Nabila  

# Why this project matters:  
This project is an entertaining and interactive way for users to learn more about F1 racing.  

# Minimum Viable Product (MVP) Scope  

# Core Features:  
Features that must be completed:  
- Creating/Logging in/Having an account  
- Racing display (+ moving vehicles shown during race)  
- Ability to modify vehicles  
- Shop to buy modifications for vehicles  
- Saving user progress  
- Ability to race more than once  
- Change race results depending on randomized weather/track  
- Ability to compare race results  

# Stretch Features:  
- Reputation System: the higher your reputation, the more money the user will earn after a race, with or without winning. Reputation increases more with the higher win streak you get.  
- Skipping races: displays the race conditions/track before the race begins. Gives the user the option to skip the race. If the user skips the race, reputation takes a hit but the win streak is maintained.  
- Aesthetic customization: change the way the car looks based on user choices and car kit  
- Randomly Occurring Events (like freak accidents)  
- Racers interacting with other racers (if a racer gets into a freak accident, racers behind them can crash into them)

# Explicit Non-Goals:  
- Repetitiveness  
- Lack of thrills

# Intentionally Excluded Features:  
- Manually driving the car  
- Intentionally sabotaging other drivers

# Team Ownership Plan  
| Team Member | Primary Ownership | Secondary Ownership  | Specific Deliverables                        |
|-------------|-------------------|----------------------|----------------------------------------------|
| Sofya       | game.py           | serve.py, javascript | Dynamic content                              |
| Richard     | db.py             | openf1.py, auth.py   | Organizing database, Updating user session   |
| Nabila      | sim.py            | API files            | working simulation engine, implementing APIs |
| Aabdullah   | frontend          | CSS, HTML            | visuals                                      |

# Component List:  
- Flash routing (serve.py): Logging in, opening a race’s info before the race happens, calling functions, returning a page or JSON  
- Authentication module (auth.py): Register, login, logout, password hashing using werkzeug.  
- Database module (db.py): SQLite code, creates tables w/ users, cars, results, and whatever the API cache contains.  
- API files (openf1.py, weather api, etc)  
- Simulation engine (sim.py)  
- User Profile (user.py) Shows the current amount of money, available cars, and available modifications  
- Game logic (game.py): For the money, upgrades, and your season progression  
- Templates: Jinja and HTML to render each page  
- Static files: CSS And JavaScript  

# Component Map:  
```mermaid
flowchart TD
    A[Browser]
    B[HTML Templates]
    C[CSS]
    D[serve.py]
    E[user.py]
    F[auth.py]
    G[db.py]
    H[sim.py]
    I[game.py]
    K[(website.db)]
    L[TABLE users]
    M[TABLE cars]
    N[TABLE results]
    O[openf1.py]
    P[API Files]

    A --> B
    C --> B
    B --> D
    D <--> E
    D <--> F
    D <--> G
    D <--> H
    D <--> I
    G <--> K
    K <--> L
    K <--> M
    K <--> N
    P --> O
    O --> K
```

# HTML Templates:  

# index.html  
forward-facing landing page. (IF logged in, serve.py redirects to profile.html)  
- Description about app’s purpose  
- Button to signup.html

# signup.html  
user login/signup page. (IF logged in, serve.py redirects to profile.html)  
- when user first renders signup.html, shows form to login but provides link to “sign up”  
  - In login.html: “Don't have an account yet? <a href="/signup">Sign up</a>”  
- Link redirects to signup.html, shows form to sign up  
- redirects to profile.html if login/signup information is applicable according to user.py  

# profile.html  
landing page for logged-in users (IF NOT logged in, serve.py redirects to index.html)  
- Displays the user’s current stats, including:  
  - How much money they have  
  - What vehicles they own  
  - Modifications they can apply  
  - Wins and Losses  
- Includes a “start game button” that redirects to game.html  
- Includes a “buy upgrades” button that redirects to shop.html

# shop.html  
page where you can buy new items (IF NOT logged in, serve.py redirects to index.html)  
- Displays item lists sorted by category, including:  
  - Vehicles  
  - Modifications  
- Each item will have a pricetag  
- When an item is bought it will deduct the pricetag amount from the user’s money amount, unless the user does not have enough money  
- If the user cannot afford an item but attempts to buy it, an error message will pop up

# game.html  
page to play the game (IF NOT logged in, serve.py redirects to index.html)  
- The user will compete against several other fake users  
- The user will need to make strategic decisions about customization to win  
- An element of chance will be added to the game  
- Weather conditions affect car speeds  

# Site map:
```mermaid
flowchart TD
    A["index.html"]
    B["signup.html"]
    C["profile.html"]
    D["game.html"]
    E["shop.html"]

    A --> |"Signup/Login"| B
    A --> |"If Logged in"| C
    B --> |"Unsuccessful login/signup"| B
    B --> |"Successful Login/Signup"| C
    C --> |"Play Game"| D
    D --> |"End/Finish Game"| C
    C --> |"Browse Vehicles/Modifications"| E
    E --> |"Buy A Vehicle/Modification"| C
    C --> |"Logout"| A
```

# Database organization:

# Users  
| Column | Type |
| --- | --- |
| User_id (PRIMARY KEY) | TEXT    |
| password_hash         | TEXT    |
| money                 | INTEGER |
| season_year           | INTEGER |
| next_round            | INTEGER |

# Cars  
| Column | Type |
| --- | --- |
| car_id (PRIMARY KEY, autoincrement) | INTEGER |
| user_id (FOREIGN KEY, unique)       | TEXT    |
| Engine_level                        | INTEGER |
| aero_level                          | INTEGER |
| chassis_level                       | INTEGER |
| reliability_level                   | INTEGER |
| pitcrew_level                       | INTEGER |
| More Levels TBD                     |         |

# Race Results  
| Column | Type |
| --- | --- |
| result_id (PRIMARY KEY, autoincrement) | INTEGER               |
| User_id (FOREIGN KEY)                  | TEXT                  |
| season_year                            | INTEGER               |
| round                                  | INTEGER               |
| finish position                        | INTEGER (null if DNF) |
| total time                             | REAL (in seconds)     |
| Prize money                            | INTEGER               |
| More Results TBD                       |                       |

# API Endpoints/Database Design  
| Column | Type |
| --- | --- |
| driver_number                                | Pull the driver number |
| speed                                        | Speed of car           |
| lap_duration                                 | Duration of Lap        |
| /gridpoints/{office}/{x},{y}/forecast/hourly | Hour-by-Hour forecast  |

# APIs we will use:  
| API name                                         | What we use it for |
|--------------------------------------------------|--------------------|
| OpenF1 (https://openf1.org/)                     | F1 data            |
| Weather API (https://api.weather.gov/)           | Weather data       |
| Free Sound API (https://freesound.org/docs/api/) | Sound effects      |

# Testing Methodology:  

# General:  
- Confirm that login/logout/signup works with multiple dummy accounts  
- Confirm that user data is being saved in the database and can be recalled  
- Confirm that writing code-breaking usernames/passwords (ex: sqlite commands) does not break code  
- Make sure all databases get initiated correctly

# APIs:  
- Make sure all APIs can be pulled from (by pulling from the APIs)  
- Confirm that API databases save API information (by SELECTing from the APIs)

# Simulation:  
- Print the results of several races with a variation of vehicles participating to ensure that race results are legitimate.    
- Run through the same race multiple times with different upgrades on the user vehicle to ensure that upgrades affect car performance

# JavaScript:  
- Visually ascertain that races, the shop, and other visuals are all visible.

# Game Logic:  
- Ensure that purchasing upgrades takes money and adds upgrades (by making sure such changes are saved in the appropriate database)  
- Ensure that winning the race wins the user money  
- Ensure that user can start the race in an intuitive manner  
- Ensure that user receives race results in a user-friendly way  

# Timeline:  
- `Tues 12/15`: Finalize design doc and file structure  
- `Wed 12/16`: Implement user login (auth.py) and basic landing page  
- `Thurs 12/17`: Implement skeleton database structure and OpenF1 API.  
- `Fri 12/18`:  Implement basics of different site pages (landing, race track, shop, results), finish game logic, have the capabilities to run a race at least once  
- `Sun 12/20`:  Have the capabilities to run races repeatedly on different tracks + finish shop/results  
- `Mon 12/21`:  Finish frontend (with sound effects), implement weather  
- `Tues 12/22`:  Stretch Features/Bug testing  
- `Wed 12/23`:  Scrutinize! Submit! Selebrate!  

# Completion Criteria (“Definition of ‘Done’”):  
- Core features implemented and functional  
- API requirement is met and all APIs are fully integrated  
- All devos satisfied with amount of stretch features implemented  
- Testing for all stretch features accomplished  
- Target Ship Date reached  
