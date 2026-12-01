"""
Quiz 5 practice set-up script.  DO NOT CHANGE.

The set-up cells for Questions (A) and (B) run this script with
    %run quiz_data/practice_q5_set_up.py

It does three things:
  - It replaces requests.get with a function that reads saved copies of
    the Star Wars API's JSON from the folder quiz_data/practice_cache
    instead of the internet. A url with no saved copy gets status code 404.
  - It defines HEADERS, the User-Agent to send with requests.
  - It defines
      planets      a dictionary of every planet, mapping its name to its url,
                   read from quiz_data/swapi_planets.csv
      planet_name  one planet picked at random, and
      planet_url   its url
      people       a dictionary of 5 people picked at random, mapping each
                   name to its url, read from quiz_data/swapi_people.csv
    The random picks are different every time this script runs.
"""

import json
import os
import random

import pandas as pd
import requests
import numpy as np

CACHE_FOLDER = "quiz_data/practice_cache"
BASE_URL = "https://swapi.info/api/"

HEADERS = {"User-Agent": "DATASCI185 quiz (Emory University)"}


# ---------- read the API from the cache folder ----------

class CachedResponse:
    """Stands in for a response: reads the JSON saved in the cache folder instead of the internet."""

    def __init__(self, url):
        self.url = url
        # e.g. "https://swapi.info/api/people/1" -> "quiz_data/practice_cache/people_1.json"
        path = str(url).replace(BASE_URL, "").strip("/").replace("/", "_")
        self.file_name = CACHE_FOLDER + "/" + path + ".json"
        if str(url).startswith(BASE_URL) and os.path.exists(self.file_name):
            self.status_code = 200
        else:
            self.status_code = 404

    def __repr__(self):
        return f"<Response [{self.status_code}]>"

    def json(self):
        if self.status_code != 200:
            return {"detail": "Not found"}
        with open(self.file_name, "r", encoding = "utf-8") as file:
            return json.load(file)


def get_from_cache(url, headers = None, **kwargs):
    return CachedResponse(url)


requests.get = get_from_cache


# ---------- planets, for Question (A) ----------

planets_table = pd.read_csv("quiz_data/swapi_planets.csv")

planets = {}
for i in range(len(planets_table)):
    planets[planets_table["name"][i]] = planets_table["url"][i]

# one planet picked at random: this changes every time this script runs
planet_name = random.choice(list(planets.keys()))
planet_url = planets[planet_name]


# ---------- people, for Question (B) ----------

people_table = pd.read_csv("quiz_data/swapi_people.csv")

all_people = {}
for i in range(len(people_table)):
    all_people[people_table["name"][i]] = people_table["url"][i]

# 5 people picked at random: this changes every time this script runs
people = {}
for name in random.sample(list(all_people.keys()), k = 5):
    people[name] = all_people[name]



# ---------- create "trips", for Question (C) ----------

def question_c():
    rng = np.random.default_rng()
    n_rows = 30

    words = {3: "three", 5: "five", 8: "eight", 11: "eleven", 12: "twelve",
            15: "fifteen", 20: "twenty", 30: "thirty", 40: "forty"}

    def messy_duration(style):
        v = int(rng.integers(3, 60))
        if style == "unit":  return f"{v} min"
        if style == "paren": return f"({v})"
        if style == "word":  return words[int(rng.choice(list(words)))]
        if style == "neg":   return f"-{v}"
        if style == "dec":   return f"{v}.5"
        return f"1,{int(rng.integers(0, 1000)):03d}"

    def distinct_messy(styles, avoid=()):
        out = []
        for s in styles:
            val = messy_duration(s)
            while val in out or val in avoid:
                val = messy_duration(s)
            out.append(val)
        return out

    all_styles = ["unit", "paren", "word", "neg", "dec", "comma"]
    rider_type = rng.choice(["member", "casual"], n_rows)
    while min((rider_type == "member").sum(), (rider_type == "casual").sum()) < 10:
        rider_type = rng.choice(["member", "casual"], n_rows)

    duration = [str(int(x)) for x in rng.integers(3, 60, n_rows)]
    casual_pool = distinct_messy([rng.choice(["neg", "dec"]), "unit"] + list(rng.choice(all_styles, 2)))
    member_pool = distinct_messy(list(rng.choice(all_styles, 3)), avoid=casual_pool)

    casual_idx = rng.choice(np.where(rider_type == "casual")[0], 6, replace=False)
    casual_vals = casual_pool + list(rng.choice(casual_pool, 2))
    rng.shuffle(casual_vals)
    for i, v in zip(casual_idx, casual_vals):
        duration[i] = v
    member_idx = rng.choice(np.where(rider_type == "member")[0], 3, replace=False)
    for i, v in zip(member_idx, member_pool):
        duration[i] = v

    trips = pd.DataFrame({
        "trip_id": [f"T{i:02d}" for i in range(1, n_rows + 1)],
        "rider_type": rider_type,
        "duration": duration,
    })
    return trips


# ---------- create "inventory", for Question (D) ----------

def question_d():
    rng = np.random.default_rng()
    n_rows = 25

    number_words = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight",
                    "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
                    "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]

    def messy_count(v, style):
        if style == "word":  return number_words[v]
        if style == "paren": return f"({v})"
        return f"{v} units"

    pairs = []
    while len(pairs) < 5:
        v = int(rng.integers(1, 21))
        s = messy_count(v, rng.choice(["word", "paren", "unit"]))
        if s not in [p[0] for p in pairs]:
            pairs.append((s, v))

    count = [str(int(x)) for x in rng.integers(1, 21, n_rows)]
    bad_idx = rng.choice(n_rows, 9, replace=False)
    bad_vals = pairs + [pairs[int(k)] for k in rng.choice(5, 4)]
    for i, (s, v) in zip(bad_idx, bad_vals):
        count[i] = s

    order = rng.permutation(5)
    corrupted    = [pairs[k][0] for k in order]
    replacements = [pairs[k][1] for k in order]

    parts = ["bolt", "nut", "washer", "screw", "rivet", "pin", "clip", "hinge", "bracket", "anchor"]
    inventory = pd.DataFrame({
        "item": [f"{parts[i % len(parts)]}_{i // len(parts) + 1}" for i in range(n_rows)],
        "count": count,
    })
    return inventory, corrupted, replacements


# ---------- create "df_region", for Question (E) ----------

def question_e():
    state_lst = [
        "Alabama", "Alaska", "Arizona", "Arkansas", "California",
        "Colorado", "Connecticut", "Delaware", "District of Columbia", "Florida",
        "Georgia", "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa",
        "Kansas", "Kentucky", "Louisiana", "Maine", "Maryland",
        "Massachusetts", "Michigan", "Minnesota", "Mississippi", "Missouri",
        "Montana", "Nebraska", "Nevada", "New Hampshire", "New Jersey",
        "New Mexico", "New York", "North Carolina", "North Dakota", "Ohio",
        "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island", "South Carolina",
        "South Dakota", "Tennessee", "Texas", "Utah", "Vermont",
        "Virginia", "Washington", "West Virginia", "Wisconsin", "Wyoming"
    ]

    region_lst = [
        "South", "West", "West", "South", "West",
        "West", "Northeast", "South", "South", "South",
        "South", "West", "West", "Midwest", "Midwest", "Midwest",
        "Midwest", "South", "South", "Northeast", "South",
        "Northeast", "Midwest", "Midwest", "South", "Midwest",
        "West", "Midwest", "West", "Northeast", "Northeast",
        "West", "Northeast", "South", "Midwest", "Midwest",
        "South", "West", "Northeast", "Northeast", "South",
        "Midwest", "South", "South", "West", "Northeast",
        "South", "West", "South", "Midwest", "West"
    ]

    df_region = pd.DataFrame({"state": state_lst, "region":region_lst})
    return df_region