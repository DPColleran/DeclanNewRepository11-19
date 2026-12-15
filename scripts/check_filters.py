"""Compute key numbers for three filter combinations, independently of the website.

Reads data/college_town_home_sales.csv with Python's csv module and prints the number of
matching sales and their median sale price, using the same rules as the home page:

- Only sales from $10,000 to $5,000,000 (both ends included) are counted.
- Year comes from the first four characters of sale_date. Blank sale_date matches only "All years".
- has_garage, has_basement and has_fireplace: 1 = yes, 0 = no, blank = unknown.
- Medians are over the sales that pass the price scope and every filter.

Run from the repository root:  python3 scripts/check_filters.py
"""

import csv
import statistics
from pathlib import Path

CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "college_town_home_sales.csv"
PRICE_MIN = 10_000
PRICE_MAX = 5_000_000

# Each combination names the filters that are set. Anything not named is "All" or "Any".
COMBINATIONS = {
    "A: Purdue University, 3 bedrooms, sold in 2024": {
        "campus": "Purdue University", "beds": "3", "year": "2024",
    },
    "B: Ann Arbor, MI with garage yes, fireplace no, basement unknown": {
        "city": "Ann Arbor, MI", "garage": "yes", "fireplace": "no", "basement": "unknown",
    },
    "C: Prices from $300,000 to $700,000, sold in 2025, any city": {
        "min": 300_000, "max": 700_000, "year": "2025",
    },
}


def yes_no_unknown(raw):
    return {"1": "yes", "0": "no"}.get(raw, "unknown")


def load_sales():
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def matches(row, f):
    price = int(row["sale_price"])
    if not (PRICE_MIN <= price <= PRICE_MAX):
        return False
    if price < f.get("min", PRICE_MIN) or price > f.get("max", PRICE_MAX):
        return False
    if "campus" in f and row["university"] != f["campus"]:
        return False
    if "city" in f and f"{row['city']}, {row['state']}" != f["city"]:
        return False
    if "year" in f and row["sale_date"][:4] != f["year"]:
        return False
    if "beds" in f and row["beds"].strip() != f["beds"]:
        return False
    for key, column in (("garage", "has_garage"), ("basement", "has_basement"), ("fireplace", "has_fireplace")):
        if key in f and yes_no_unknown(row[column]) != f[key]:
            return False
    return True


def main():
    rows = load_sales()
    print(f"Rows in CSV: {len(rows):,}")
    for label, f in COMBINATIONS.items():
        prices = [int(r["sale_price"]) for r in rows if matches(r, f)]
        median = statistics.median(prices) if prices else None
        median_text = f"${median:,.0f}" if median is not None else "no sales"
        print(f"{label}\n    sales: {len(prices):,}    median: {median_text}")


if __name__ == "__main__":
    main()
