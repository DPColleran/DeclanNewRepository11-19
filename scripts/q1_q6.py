"""Compute Q1 to Q6 for the home page and print the same answers and table values the page shows.

Reads data/college_town_home_sales.csv with Python's csv module (no page code is reused), so
comparing this output with the page checks the page's arithmetic.

Rules (from the assignment):
- Price scope $10,000 to $5,000,000, both ends included, except Q2, which uses all rows.
- Medians unless a question asks for a mean.
- Campus area = university column. City = city and state.
- Days on market = contract_date minus list_date, rows with both dates only.
- Year comes from sale_date.
- Prices are rounded to whole dollars; everything else to one decimal.
- Ties are reported in full.

Run from the repository root:  python3 scripts/q1_q6.py
"""

import csv
import statistics
from collections import defaultdict
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "college_town_home_sales.csv"
PRICE_MIN = 10_000
PRICE_MAX = 5_000_000


def money(v):
    return "$" + f"{Decimal(v).quantize(Decimal('1'), rounding=ROUND_HALF_UP):,}"


def one_dp(v):
    return str(Decimal(v).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def pct(v, signed=False):
    text = one_dp(v * 100)
    if signed and v > 0:
        text = "+" + text
    return text + "%"


def count(n):
    return f"{n:,}"


def join_names(names):
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def top_tied(rows, key, pick):
    values = [r[key] for r in rows]
    best = max(values) if pick == "max" else min(values)
    return [r for r in rows if r[key] == best]


def load():
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        out = []
        for r in csv.DictReader(f):
            tax = r["tax_annual_amount"]
            out.append({
                "campus": r["university"],
                "city": f"{r['city']}, {r['state']}",
                "year": r["sale_date"][:4],
                "price": int(r["sale_price"]),
                "list": r["list_date"],
                "contract": r["contract_date"],
                "tax": None if tax == "" else float(tax),
                "beds": None if r["beds"].strip() == "" else int(r["beds"]),
                "miles": None if r["miles_to_campus"] == "" else float(r["miles_to_campus"]),
                "month": int(r["sale_date"][5:7]) if r["sale_date"] else None,
                "listing_id": r["listing_id"],
                "address": (r["address_street"], r["city"], r["state"], r["zipcode"]),
                "garage": r["has_garage"],
                "basement": r["has_basement"],
                "fireplace": r["has_fireplace"],
                "sale_date": r["sale_date"],
                "lat": float(r["latitude"]),
                "lon": float(r["longitude"]),
                # Blank or 0 living area means unknown, so it is None.
                "living": None if r["living_area_sqft"].strip() in ("", "0") or float(r["living_area_sqft"]) == 0
                          else float(r["living_area_sqft"]),
            })
        return out


def in_scope(s):
    return PRICE_MIN <= s["price"] <= PRICE_MAX


def q1(rows):
    groups = defaultdict(list)
    for s in rows:
        if in_scope(s):
            groups[s["city"]].append(s["price"])
    out = [{"name": k, "count": len(v), "median": statistics.median(v)} for k, v in groups.items()]
    out.sort(key=lambda r: -r["median"])
    return out, top_tied(out, "median", "max")


def q2(rows):
    groups = defaultdict(list)
    for s in rows:
        groups[s["city"]].append(s["price"])
    out = []
    for k, v in groups.items():
        m, md = sum(v) / len(v), statistics.median(v)
        out.append({"name": k, "count": len(v), "mean": m, "median": md, "gap": (m - md) / md})
    out.sort(key=lambda r: -r["gap"])
    top = top_tied(out, "gap", "max")
    city_prices = [s["price"] for s in rows if s["city"] == top[0]["name"]]
    return out, top, max(city_prices), sum(1 for p in city_prices if p > PRICE_MAX)


def q3(rows):
    def means(items):
        groups = defaultdict(list)
        for s in items:
            groups[s["city"]].append(s["price"])
        return {k: sum(v) / len(v) for k, v in groups.items()}

    all_means = means(rows)
    valid_means = means([s for s in rows if in_scope(s)])

    def ranks(m):
        order = sorted(m.items(), key=lambda kv: -kv[1])
        return {k: i + 1 for i, (k, _) in enumerate(order)}

    r_all, r_valid = ranks(all_means), ranks(valid_means)
    out = [{
        "name": k,
        "mean_all": all_means[k], "rank_all": r_all[k],
        "mean_valid": valid_means[k], "rank_valid": r_valid[k],
        "places": r_all[k] - r_valid[k],
    } for k in all_means]
    out.sort(key=lambda r: r["rank_all"])
    return out


def q4(rows):
    scoped = [s for s in rows if in_scope(s)]
    campuses = sorted({s["campus"] for s in rows if s["campus"] != ""})
    out = []
    for c in campuses:
        a = [s["price"] for s in scoped if s["campus"] == c and s["year"] == "2024"]
        b = [s["price"] for s in scoped if s["campus"] == c and s["year"] == "2025"]
        if not a or not b:
            continue
        ma, mb = statistics.median(a), statistics.median(b)
        out.append({"name": c, "m2024": ma, "n2024": len(a), "m2025": mb, "n2025": len(b),
                    "change": (mb - ma) / ma})
    out.sort(key=lambda r: -r["change"])
    largest = top_tied(out, "change", "max")
    decreases = [r for r in out if r["change"] < 0]
    return out, largest, decreases


def q5(rows):
    groups = defaultdict(list)
    for s in rows:
        if in_scope(s) and s["list"] and s["contract"]:
            days = (date.fromisoformat(s["contract"]) - date.fromisoformat(s["list"])).days
            groups[s["campus"]].append(days)
    out = [{"name": k, "count": len(v), "median": statistics.median(v)} for k, v in groups.items()]
    out.sort(key=lambda r: r["median"])
    return out, top_tied(out, "median", "min"), top_tied(out, "median", "max")


def q6(rows):
    totals = {}
    for s in rows:
        if not in_scope(s) or s["tax"] is None or not (0 < s["tax"] < 0.1 * s["price"]):
            continue
        t = totals.setdefault(s["campus"], {"name": s["campus"], "tax": 0.0, "price": 0, "count": 0})
        t["tax"] += s["tax"]
        t["price"] += s["price"]
        t["count"] += 1
    out = [dict(t, burden=t["tax"] / t["price"]) for t in totals.values()]
    out.sort(key=lambda r: -r["burden"])
    return out, top_tied(out, "burden", "max"), top_tied(out, "burden", "min")


def main():
    rows = load()
    print(f"Rows in CSV: {count(len(rows))}")

    out, top = q1(rows)
    t = top
    print("\nQ1")
    print("  Answer: " + (
        f"{t[0]['name']} has the highest median sale price, at {money(t[0]['median'])} ({count(t[0]['count'])} sales)."
        if len(t) == 1 else
        f"{join_names([r['name'] for r in t])} tie for the highest median sale price, at {money(t[0]['median'])}."))
    for r in out:
        print(f"  {r['name']} | {count(r['count'])} | {money(r['median'])}")

    out, top, max_sale, n_above = q2(rows)
    t = top[0]
    print("\nQ2")
    print(f"  Answer: {t['name']} has the largest gap: its mean sale price is {pct(t['gap'])} above its median. "
          f"The gap comes from very large sales. Its highest sale is {money(max_sale)}, "
          f"and {count(n_above)} of its sales are above $5,000,000.")
    for r in out:
        print(f"  {r['name']} | {count(r['count'])} | {money(r['mean'])} | {money(r['median'])} | {pct(r['gap'])}")

    out = q3(rows)
    changed = [r for r in out if r["places"] != 0]
    print("\nQ3")
    if not changed:
        print("  Answer: No city changes rank.")
    else:
        parts = []
        for r in changed:
            n = abs(r["places"])
            parts.append(f"{r['name']} moves from {r['rank_all']} to {r['rank_valid']} "
                         f"({n} {'place' if n == 1 else 'places'} {'up' if r['places'] > 0 else 'down'})")
        print("  Answer: Cities that change rank: " + "; ".join(parts) +
              f". The other {len(out) - len(changed)} cities keep their rank.")
    for r in out:
        places = f"+{r['places']}" if r["places"] > 0 else str(r["places"])
        print(f"  {r['name']} | {money(r['mean_all'])} | {r['rank_all']} | {money(r['mean_valid'])} | "
              f"{r['rank_valid']} | {places}")

    out, largest, decreases = q4(rows)
    print("\nQ4")
    dec = ("No campus area had a decrease." if not decreases else
           "Decreases: " + join_names([f"{r['name']} ({pct(r['change'], True)})" for r in decreases]) + ".")
    print(f"  Answer: {join_names([r['name'] for r in largest])} had the largest increase, "
          f"{pct(largest[0]['change'], True)}. {dec}")
    for r in out:
        print(f"  {r['name']} | {money(r['m2024'])} | {count(r['n2024'])} | {money(r['m2025'])} | "
              f"{count(r['n2025'])} | {pct(r['change'], True)}")

    out, fastest, slowest = q5(rows)
    print("\nQ5")
    print(f"  Answer: Slowest: {join_names([r['name'] for r in slowest])}, at {one_dp(slowest[0]['median'])} days"
          f"{' (tied)' if len(slowest) > 1 else ''}. Fastest: {join_names([r['name'] for r in fastest])}, "
          f"at {one_dp(fastest[0]['median'])} days{' (tied)' if len(fastest) > 1 else ''}.")
    for r in out:
        print(f"  {r['name']} | {count(r['count'])} | {one_dp(r['median'])}")

    out, highest, lowest = q6(rows)
    print("\nQ6")
    print(f"  Answer: Highest tax burden: {join_names([r['name'] for r in highest])}, at {pct(highest[0]['burden'])}. "
          f"Lowest: {join_names([r['name'] for r in lowest])}, at {pct(lowest[0]['burden'])}.")
    for r in out:
        print(f"  {r['name']} | {count(r['count'])} | {money(r['tax'])} | {money(r['price'])} | {pct(r['burden'])}")


if __name__ == "__main__":
    main()
