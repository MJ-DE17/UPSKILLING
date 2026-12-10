import json
import pathlib
from collections import Counter

RAW = pathlib.Path("data")
OUT = pathlib.Path("data/slice")
OUT.mkdir(parents=True, exist_ok=True)

BUSINESS = RAW / "yelp_academic_dataset_business.json"
REVIEW = RAW / "yelp_academic_dataset_review.json"
CITY =  "Tucson"
MAX_REVIEWS = 100_000

# Step 1: find the biggest cities
cities = Counter()
with open(BUSINESS, encoding="utf-8") as f:
    for line in f:
        cities[json.loads(line)["city"]] += 1
print("Top cities:", cities.most_common(5))

if CITY is None:
    raise SystemExit("Set CITY at the top of the script, then run again.")

# Step 2: keep that city's businesses
ids = set()
with open(BUSINESS, encoding="utf-8") as f, \
     open(OUT / "business.jsonl", "w", encoding="utf-8") as out:
    for line in f:
        b = json.loads(line)
        if b["city"] == CITY:
            ids.add(b["business_id"])
            out.write(line)
print(f"Kept {len(ids)} businesses in {CITY}")

# Step 3: keep their reviews, up to a cap
n = 0
with open(REVIEW, encoding="utf-8") as f, \
     open(OUT / "review.jsonl", "w", encoding="utf-8") as out:
    for line in f:
        if json.loads(line)["business_id"] in ids:
            out.write(line)
            n += 1
            if n >= MAX_REVIEWS:
                break
print(f"Kept {n} reviews")