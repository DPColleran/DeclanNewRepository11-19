"""Compare two cities or two campus areas, as the home page's comparison does. Prints only the results.

Uses the shared loader in scripts/q1_q6.py. Uses the price rule ($10,000 to $5,000,000, both ends included).
Optional --year and --beds limit the sales the same way the year and bedroom filters do. The City and Campus
filters never apply to the comparison, because the comparison itself chooses those.

Run from the repository root:
  python3 scripts/compare_places.py --type city --a "Ann Arbor, MI" --b "Madison, WI"
  python3 scripts/compare_places.py --type campus --a "University of Michigan" --b "University of Wisconsin-Madison" --year 2025
"""

import argparse
import statistics
from decimal import Decimal, ROUND_HALF_UP

from q1_q6 import PRICE_MAX, PRICE_MIN, count, load, money


def pct(v):
    return str(Decimal(v * 100).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)) + "%"


def main():
    parser = argparse.ArgumentParser(description="Compare two cities or campus areas.")
    parser.add_argument("--type", choices=["city", "campus"], required=True)
    parser.add_argument("--a", required=True)
    parser.add_argument("--b", required=True)
    parser.add_argument("--year", default=None)
    parser.add_argument("--beds", type=int, default=None)
    args = parser.parse_args()

    key = "city" if args.type == "city" else "campus"
    sales = [s for s in load() if PRICE_MIN <= s["price"] <= PRICE_MAX]
    if args.year is not None:
        sales = [s for s in sales if s["year"] == args.year]
    if args.beds is not None:
        sales = [s for s in sales if s["beds"] == args.beds]

    def stats(name):
        prices = [s["price"] for s in sales if s[key] == name]
        return {"count": len(prices), "median": statistics.median(prices) if prices else None}

    a, b = stats(args.a), stats(args.b)
    if args.a == args.b:
        answer = "Choose two different places to compare."
    elif a["count"] == 0 or b["count"] == 0:
        missing = [n for n, st in ((args.a, a), (args.b, b)) if st["count"] == 0]
        answer = f"No sales match for {' and '.join(missing)} under these filters."
    else:
        diff = a["median"] - b["median"]
        if diff == 0:
            change = "The two medians are equal."
        else:
            direction = "higher" if diff > 0 else "lower"
            change = (f"{args.a} is {money(abs(diff))} {direction} than {args.b}, "
                      f"{pct(abs(diff) / b['median'])}.")
        answer = (f"{args.a} has a median sale price of {money(a['median'])} from {count(a['count'])} sales. "
                  f"{args.b} has {money(b['median'])} from {count(b['count'])} sales. {change}")

    print(f"Answer: {answer}")
    print(f"Measure | {args.a} | {args.b}")
    med = lambda st: money(st["median"]) if st["median"] is not None else "—"
    print(f"Median sale price | {med(a)} | {med(b)}")
    print(f"Number of sales | {count(a['count'])} | {count(b['count'])}")


if __name__ == "__main__":
    main()
