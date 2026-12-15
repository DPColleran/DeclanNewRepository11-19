"""Count and median for a living-area range, as the home page computes them. Prints only the results.

Rules (the same as the page's key numbers):
- Price rule: sale_price from $10,000 to $5,000,000, both ends included.
- Living area bounds come from the data: the lowest and highest valid values (blank and 0 are not valid).
- The full default range (both ends at the data's bounds) includes sales with a blank or 0 living area.
- Any narrower range leaves those sales out, and the output says how many were left out.
- Both range ends are included. Values outside the data's bounds are clamped to them.

Also prints the city table in the order the page's table uses for a sort setting (default: median,
highest first; ties in name order).

Run from the repository root:
  python3 scripts/living_area_check.py                              # full default range
  python3 scripts/living_area_check.py --min 1500 --max 2500
  python3 scripts/living_area_check.py --min 1500 --max 2500 --sort city --dir asc
"""

import argparse
import statistics

from q1_q6 import PRICE_MAX, PRICE_MIN, count, load, money


def main():
    parser = argparse.ArgumentParser(description="Key numbers for a living-area range.")
    parser.add_argument("--min", type=float, default=None)
    parser.add_argument("--max", type=float, default=None)
    parser.add_argument("--sort", choices=["city", "count", "median"], default="median")
    parser.add_argument("--dir", choices=["asc", "desc"], default=None)
    args = parser.parse_args()

    rows = load()
    valid = [s["living"] for s in rows if s["living"] is not None]
    data_min, data_max = min(valid), max(valid)
    lo = data_min if args.min is None else max(data_min, min(args.min, data_max))
    hi = data_max if args.max is None else min(data_max, max(args.max, data_min))
    full = lo == data_min and hi == data_max

    in_price = [s for s in rows if PRICE_MIN <= s["price"] <= PRICE_MAX]
    if full:
        sales = in_price
        left_out = 0
    else:
        sales = [s for s in in_price if s["living"] is not None and lo <= s["living"] <= hi]
        left_out = sum(1 for s in in_price if s["living"] is None)

    print(f"Living area bounds in the data: {count(int(data_min))} to {count(int(data_max))} sq ft")
    print(f"Living area range used: {count(int(lo))} to {count(int(hi))} sq ft")
    print(f"Full default range (blank and zero included): {'yes' if full else 'no'}")
    print(f"Sales counted: {count(len(sales))}")
    median_text = money(statistics.median(s["price"] for s in sales)) if sales else "no sales"
    print(f"Median sale price: {median_text}")
    print(f"Sales left out for a blank or zero living area: {count(left_out)}")

    # City table, in the order the page's table uses. Ties on the sorted column are listed by name, A to Z.
    groups = {}
    for s in sales:
        groups.setdefault(s["city"], []).append(s["price"])
    rows = [{"name": k, "count": len(v), "median": statistics.median(v)} for k, v in groups.items()]
    direction = args.dir or ("asc" if args.sort == "city" else "desc")
    rows.sort(key=lambda r: r["name"])                       # name A to Z first, so ties keep that order
    sort_field = "name" if args.sort == "city" else args.sort
    rows.sort(key=lambda r: r[sort_field], reverse=(direction == "desc"))
    print(f"City table sorted by {args.sort}, {direction}:")
    for r in rows:
        print(f"  {r['name']} | {count(r['count'])} | {money(r['median'])}")


if __name__ == "__main__":
    main()
