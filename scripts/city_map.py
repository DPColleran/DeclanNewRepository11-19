"""Median location and median price for each city, for the home page map. Prints only the results.

Each marker sits at the median latitude and the median longitude of the city's sales.
Only sales inside the price scope ($10,000 to $5,000,000, both ends included) are used.
Uses the shared loader in scripts/q1_q6.py.

Run from the repository root:  python3 scripts/city_map.py
"""

import statistics
from collections import defaultdict

from q1_q6 import PRICE_MAX, PRICE_MIN, count, load, money


def main():
    groups = defaultdict(list)
    for s in load():
        if PRICE_MIN <= s["price"] <= PRICE_MAX:
            groups[s["city"]].append(s)

    print("City | Median latitude | Median longitude | Sales | Median sale price")
    for city in sorted(groups):
        rows = groups[city]
        lat = statistics.median(r["lat"] for r in rows)
        lon = statistics.median(r["lon"] for r in rows)
        price = statistics.median(r["price"] for r in rows)
        print(f"{city} | {lat:.4f} | {lon:.4f} | {count(len(rows))} | {money(price)}")
    print(f"Cities: {count(len(groups))}")


if __name__ == "__main__":
    main()
