# FORMULA 0 by Legally Distinct
_Sofya Kliuchnik, Richard Feng, Nabila Rahman, Aabdullah Jaami_
## Summary:

**“Formula 0 Racing” is a legally distinct, browser-based Formula 1 team principal simulator,** developed by the Legally Distinct devo team. 
The progression of the game is that you start with a really slow car, and you plan each race’s tire and 
pit strategy using real circuit data and weather data, and you spend your winnings from each race upgrading 
the car until you can beat everyone consistently.

## Install Guide

**Clone the repository using your CLI and Navigate to directory**
```bash
$ git clone git@github.com:stuy-softdev/LegallyDistinct_SofyaKliuchnik_sofyak2_aabdullahj_richardf105_nabilar8.git
$ cd LegallyDistinct_SofyaKliuchnik_sofyak2_aabdullahj_richardf105_nabilar8
```
**Set up virtual environment**
```bash
$ python3 -m venv .my_venv
$ . my_venv/bin/activate
```
**install python dependencies (MUST be done while in activated virtual environment)** 
```bash
(my_venv) $ pip install -r requirements.txt
(my_venv) $ deactivate
```
You have now installed every necessary package for this project (everything listed in requirements.txt).

## Launch Codes
**Prerequisite(s)**
* Email account

**Obtaining API keys**
The only API implemented that requires keys is Freesound (https://freesound.org/docs/api/overview.html).
1. Login/Create an account at https://freesound.org/
2. Go to https://freesound.org/apiv2/apply
3. Fill out "Create new API credentials." Information inputted can be bogus.
4. Copy API key provided.

**Storing API keys**
The API key obtained from previous step should be copy and pasted into app/keys/key0.