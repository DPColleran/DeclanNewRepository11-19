"""Compute Q7 to Q10 for the home page and print the same answers and table values the page shows.

Shared loading and cleaning come from scripts/q1_q6.py, so the rows are read the same way.
The page reads the same CSV in the browser, so comparing this output with the page checks its arithmetic.

Rules:
- Price scope $10,000 to $5,000,000, both ends included. A budget or price range above the
  scope is cut back to the scope. A budget below $10,000 leaves no sales in scope.
- Medians unless a question asks for a count.
- Q9 is the only question that uses all rows with a sale date (no price rule).
- Prices are rounded to whole dollars; everything else to one decimal.
- Ties are reported in full. Bedroom values are used as recorded.

Examples (run from the repository root):
  python3 scripts/q7_q10.py q7 --beds 3
  python3 scripts/q7_q10.py q8 --min 10000 --max 5000000
  python3 scripts/q7_q10.py q9 --city "Ann Arbor, MI" --year 2025
  python3 scripts/q7_q10.py q10 --campus "Purdue University" --budget 400000 --beds 3
"""

import argparse
import statistics
from collections import defaultdict
from datetime import date

from q1_q6 import PRICE_MAX, PRICE_MIN, count, join_names, load, money, one_dp, top_tied

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def in_scope(s):
    return PRICE_MIN <= s["price"] <= PRICE_MAX


def bedrooms_word(n):
    return "bedroom" if n == 1 else "bedrooms"


def sales_text(n):
    return f"{count(n)} {'sale' if n == 1 else 'sales'}"


def q7(rows, beds):
    groups = defaultdict(list)
    for s in rows:
        if in_scope(s) and s["beds"] == beds:
            groups[s["city"]].append(s["price"])
    out = [{"name": k, "count": len(v), "median": statistics.median(v)} for k, v in groups.items()]
    out.sort(key=lambda r: r["median"])
    return out, top_tied(out, "median", "min") if out else []


def q8(rows, lo, hi):
    lo, hi = max(lo, PRICE_MIN), min(hi, PRICE_MAX)
    groups = defaultdict(list)
    if lo <= hi:
        for s in rows:
            if lo <= s["price"] <= hi and s["list"] and s["contract"]:
                days = (date.fromisoformat(s["contract"]) - date.fromisoformat(s["list"])).days
                groups[s["city"]].append(days)
    out = [{"name": k, "count": len(v), "median": statistics.median(v)} for k, v in groups.items()]
    out.sort(key=lambda r: r["median"])
    return out, top_tied(out, "median", "min") if out else []


def q9(rows, city, year):
    counts = [0] * 12
    for s in rows:
        if s["city"] == city and s["year"] == year and s["month"] is not None:
            counts[s["month"] - 1] += 1
    out = [{"name": MONTHS[i], "count": c} for i, c in enumerate(counts)]
    most = max(counts)
    tied = [r for r in out if r["count"] == most] if most > 0 else []
    return out, tied


def q10(rows, campus, budget, min_beds):
    hi = min(budget, PRICE_MAX)
    matched = []
    if hi >= PRICE_MIN:
        matched = [s["miles"] for s in rows
                   if s["campus"] == campus and PRICE_MIN <= s["price"] <= hi
                   and s["beds"] is not None and s["beds"] >= min_beds
                   and s["miles"] is not None]
    median_miles = statistics.median(matched) if matched else None
    return len(matched), median_miles, hi


def print_q7(rows, beds):
    out, lowest = q7(rows, beds)
    print("Q7")
    if not out:
        print(f"  Answer: No sales in the price scope have {beds} {bedrooms_word(beds)}.")
        return
    if len(lowest) == 1:
        r = lowest[0]
        print(f"  Answer: {r['name']} has the lowest median sale price for homes with {beds} "
              f"{bedrooms_word(beds)}, at {money(r['median'])} ({sales_text(r['count'])}).")
    else:
        print(f"  Answer: {join_names([r['name'] for r in lowest])} tie for the lowest median sale price "
              f"for homes with {beds} {bedrooms_word(beds)}, at {money(lowest[0]['median'])}.")
    for r in out:
        print(f"  {r['name']} | {count(r['count'])} | {money(r['median'])}")


def print_q8(rows, lo, hi):
    eff_lo, eff_hi = max(lo, PRICE_MIN), min(hi, PRICE_MAX)
    out, shortest = q8(rows, lo, hi)
    print("Q8")
    if not out:
        print(f"  Answer: No sales from {money(eff_lo)} to {money(eff_hi)} have both a list date and a contract date.")
    elif len(shortest) == 1:
        r = shortest[0]
        print(f"  Answer: {r['name']} has the shortest median days on market, at {one_dp(r['median'])} days "
              f"({sales_text(r['count'])} used).")
    else:
        print(f"  Answer: {join_names([r['name'] for r in shortest])} tie for the shortest median days on market, "
              f"at {one_dp(shortest[0]['median'])} days.")
    if eff_lo <= eff_hi:
        print(f"  Price range: {money(eff_lo)} to {money(eff_hi)}.")
    for r in out:
        print(f"  {r['name']} | {count(r['count'])} | {one_dp(r['median'])}")


def print_q9(rows, city, year):
    out, most = q9(rows, city, year)
    print("Q9")
    total = sum(r["count"] for r in out)
    if total == 0:
        print(f"  Answer: No sales with a sale date in {year} are recorded for {city}.")
    elif len(most) == 1:
        r = most[0]
        print(f"  Answer: {r['name']} had the most sales in {city} in {year}, with {count(r['count'])}.")
    else:
        print(f"  Answer: {join_names([r['name'] for r in most])} tied for the most sales in {city} in {year}, "
              f"with {count(most[0]['count'])} each.")
    if year == "2026":
        print("  Note: 2026 is partial. The data covers January to March only.")
    for r in out:
        print(f"  {r['name']} | {count(r['count'])}")


def print_q10(rows, campus, budget, min_beds):
    n, median_miles, hi = q10(rows, campus, budget, min_beds)
    print("Q10")
    if hi < PRICE_MIN:
        print(f"  Answer: No sales can meet this budget, because the price scope starts at {money(PRICE_MIN)}. "
              f"Sales counted: 0.")
    elif n == 0:
        print(f"  Answer: No sales in {campus} cost up to {money(hi)} and have at least {min_beds} "
              f"{bedrooms_word(min_beds)}.")
    else:
        print(f"  Answer: {sales_text(n)} in {campus} cost up to {money(hi)} and have at least {min_beds} "
              f"{bedrooms_word(min_beds)}. Their median distance to campus is {one_dp(median_miles)} miles.")
    print(f"  Sales counted | {count(n)}")
    print(f"  Median miles to campus | {one_dp(median_miles) if median_miles is not None else '—'}")
    print(f"  Maximum price used | {money(hi)}")
    print(f"  Minimum bedrooms | {min_beds}")


def main():
    parser = argparse.ArgumentParser(description="Compute Q7 to Q10 for the home page.")
    sub = parser.add_subparsers(dest="question", required=True)
    p7 = sub.add_parser("q7"); p7.add_argument("--beds", type=int, required=True)
    p8 = sub.add_parser("q8"); p8.add_argument("--min", type=float, default=PRICE_MIN)
    p8.add_argument("--max", type=float, default=PRICE_MAX)
    p9 = sub.add_parser("q9"); p9.add_argument("--city", required=True); p9.add_argument("--year", required=True)
    p10 = sub.add_parser("q10"); p10.add_argument("--campus", required=True)
    p10.add_argument("--budget", type=float, required=True); p10.add_argument("--beds", type=int, required=True)
    args = parser.parse_args()

    rows = load()
    if args.question == "q7":
        print_q7(rows, args.beds)
    elif args.question == "q8":
        print_q8(rows, args.min, args.max)
    elif args.question == "q9":
        print_q9(rows, args.city, args.year)
    else:
        print_q10(rows, args.campus, args.budget, args.beds)


if __name__ == "__main__":
    main()
