"""Before-and-after medians for the $10,000 price floor, for the Insights section. Prints only the results.

Before: every sale in the city, with no price floor (sales of $0 and $100 included).
After: sales of $10,000 or more, with no ceiling. Only the floor changes between the two.
Uses the shared loader in scripts/q1_q6.py.

Run from the repository root:  python3 scripts/insight_floor.py
"""

import statistics
from collections import defaultdict

from q1_q6 import count, load, money

FLOOR = 10_000
CITIES = ["Carrboro, NC", "Ann Arbor, MI", "Athens, GA", "Charlottesville, VA"]


def main():
    rows = load()
    groups = defaultdict(list)
    for s in rows:
        groups[s["city"]].append(s["price"])

    print("City | Sales, all | Median, no floor | Sales under $10,000 | Median, $10,000 floor | Change")
    for city in CITIES:
        prices = groups[city]
        before = statistics.median(prices)
        kept = [p for p in prices if p >= FLOOR]
        after = statistics.median(kept)
        under = len(prices) - len(kept)
        print(f"{city} | {count(len(prices))} | {money(before)} | {count(under)} | {money(after)} | "
              f"{'+' if after - before > 0 else ''}{money(after - before) if after != before else '$0'}")

    all_cities = list(groups)
    changed = sum(1 for c in all_cities
                  if statistics.median(groups[c]) != statistics.median([p for p in groups[c] if p >= FLOOR]))
    print(f"Cities whose median changes with the floor: {changed} of {count(len(all_cities))}")
    before_rank = sorted(all_cities, key=lambda c: -statistics.median(groups[c]))
    after_rank = sorted(all_cities, key=lambda c: -statistics.median([p for p in groups[c] if p >= FLOOR]))
    moved = sum(1 for c in all_cities if before_rank.index(c) != after_rank.index(c))
    print(f"Cities that change position in the median ranking: {moved} of {count(len(all_cities))}")
    under_total = sum(1 for s in rows if s["price"] < FLOOR)
    print(f"Sales under the floor, all cities: {count(under_total)} of {count(len(rows))}")


if __name__ == "__main__":
    main()
