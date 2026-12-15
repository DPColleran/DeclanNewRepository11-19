"""Count the rows each rule on the site includes or excludes. Prints only the results.

Uses the shared loader in scripts/q1_q6.py, so the rows are read the same way as the answers.
The "Data and methods" section on the page computes the same counts in the browser from the CSV.
Compare this output with that section.

Run from the repository root:  python3 scripts/data_methods.py
"""

from collections import Counter

from q1_q6 import PRICE_MAX, PRICE_MIN, count, load


def main():
    rows = load()
    scoped = [s for s in rows if PRICE_MIN <= s["price"] <= PRICE_MAX]
    below = sum(1 for s in rows if s["price"] < PRICE_MIN)
    above = sum(1 for s in rows if s["price"] > PRICE_MAX)
    shared_groups = Counter(s["address"] for s in rows)
    shared = [n for n in shared_groups.values() if n > 1]
    results = [
        ("All rows in the CSV", len(rows)),
        ("Price rule: sales below $10,000 (excluded)", below),
        ("Price rule: sales above $5,000,000 (excluded)", above),
        ("Price rule: total excluded", below + above),
        ("Price rule: sales inside the rule", len(scoped)),
        ("Days on market: rows with both dates", sum(1 for s in rows if s["list"] and s["contract"])),
        ("Days on market: rows missing list or contract date (excluded from Q5 and Q8)",
         sum(1 for s in rows if not (s["list"] and s["contract"]))),
        ("Days on market: inside the rule with both dates",
         sum(1 for s in scoped if s["list"] and s["contract"])),
        ("Blank beds (left out of bedroom counts)", sum(1 for s in rows if s["beds"] is None)),
        ("Blank miles_to_campus (left out of Q10)", sum(1 for s in rows if s["miles"] is None)),
        ("Blank sale_date (left out of the year filter, Q4 and Q9)", sum(1 for s in rows if not s["sale_date"])),
        ("Blank tax_annual_amount, all rows (left out of Q6)", sum(1 for s in rows if s["tax"] is None)),
        ("Blank has_garage (shown as Unknown)", sum(1 for s in rows if s["garage"] == "")),
        ("Blank has_basement (shown as Unknown)", sum(1 for s in rows if s["basement"] == "")),
        ("Blank has_fireplace (shown as Unknown)", sum(1 for s in rows if s["fireplace"] == "")),
        ("Q6: sales inside the rule with blank tax (excluded)", sum(1 for s in scoped if s["tax"] is None)),
        ("Q6: sales inside the rule, tax of $0 or less (excluded)",
         sum(1 for s in scoped if s["tax"] is not None and s["tax"] <= 0)),
        ("Q6: sales inside the rule, tax of 10% or more of price (excluded)",
         sum(1 for s in scoped if s["tax"] is not None and s["tax"] > 0 and s["tax"] >= 0.10 * s["price"])),
        ("Q6: sales counted", sum(1 for s in scoped if s["tax"] is not None and 0 < s["tax"] < 0.10 * s["price"])),
        ("Q9: rows with a sale date (all rows, no price rule)", sum(1 for s in rows if s["month"] is not None)),
        ("Rows sharing an address with another row (kept, never removed)", sum(shared)),
        ("Distinct addresses those rows share", len(shared)),
        ("Campus areas in the data", len({s["campus"] for s in rows if s["campus"] != ""})),
        ("Cities in the data", len({s["city"] for s in rows})),
    ]
    for label, value in results:
        print(f"{label} | {count(value)}")


if __name__ == "__main__":
    main()
