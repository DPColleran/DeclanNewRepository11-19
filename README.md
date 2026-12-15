# Home prices in college towns

**Live site:** https://dpcolleran.github.io/DeclanNewRepository11-19/

**Question:** How do typical home prices compare across the college towns in the College-town home sales dataset?

**Audience:** People deciding where to buy or rent near a university campus, such as students, university staff and families.

## What's on the site

- **Home page:** the median sale price for each city, as a chart and a sortable table. Filters for campus area, city, year sold, bedrooms, price range, garage, basement, fireplace and living area update the key numbers, the chart and the table.
- **Compare two places:** a side-by-side comparison of two cities or two campus areas, using the filtered sales.
- **Six questions across the full dataset (Q1 to Q6):** each has a written answer, a chart and a table.
- **Four questions you can set (Q7 to Q10):** each has its own settings, and its answer updates when they change.
- **Insights:** how the $10,000 price floor changes city medians.
- **Data and methods:** the price rule, how missing values are handled, how days on market is computed, the chart types, and the number of rows each rule affects.

Filter and question settings are stored in the page address, so a copied link shows the same view. The site has a light and a dark mode, and it follows the operating system setting until a visitor chooses one.

## Built with

This site was built with [Claude Code](https://claude.com/claude-code), using Claude Haiku 5.5 (`claude-haiku-5-5`). The project instructions for the AI coding agent are in `AGENTS.md`, and the work was done in small steps, each reviewed before it was merged.

## Run it locally

The page loads `data/college_town_home_sales.csv` in the browser, so it must be served over HTTP rather than opened as a file.

1. Open a terminal in this folder.
2. Run `python3 -m http.server 8000`.
3. Open http://localhost:8000 in a browser.

The scripts need Python 3 only. They use the standard library, and no install step is needed.

## Scripts

Every number on the site is computed from the CSV. The scripts in `scripts/` check those numbers from outside the browser. Each one prints only results.

| Script | What it does |
|---|---|
| `scripts/q1_q6.py` | Shared loader and cleaning, and the answers and tables for Q1 to Q6. Other scripts import its loader. |
| `scripts/q7_q10.py` | Answers and tables for Q7 to Q10. Takes each question's settings as arguments. |
| `scripts/compare_places.py` | The comparison of two cities or campus areas. |
| `scripts/living_area_check.py` | Key numbers and the city table for a living-area range. |
| `scripts/data_methods.py` | The number of rows each rule includes or excludes. |
| `scripts/insight_floor.py` | Before-and-after medians for the $10,000 price floor. |

For example, `python3 scripts/q7_q10.py q7 --beds 3` prints the answer for Q7 with three bedrooms.

## Data notes

- **Price rule.** A sale counts only when its price is from $10,000 to $5,000,000, with both ends included. A sale outside that range is never counted. The rule applies to the key numbers, the home chart and table, Q1, the valid-price ranking in Q3, Q4 to Q8, and Q10. Q2, the all-rows ranking in Q3, and Q9 use all rows instead. The Data and methods section on the site gives the number of sales the rule leaves out.
- **Medians.** Medians are used unless a question asks for a count or a mean. When two or more cities or campus areas tie, every tied name is reported.
- **Days on market.** Contract date minus list date, in days, for sales with both dates. Blank dates are not treated as zero, and sale date is not used.
- **Missing values.** Blank bedrooms, distance to campus, sale date and tax amount are left out of only the questions that need them. Blank garage, basement and fireplace values are Unknown, not No. A blank or zero living area is unknown: it is counted at the full living-area range and left out of any narrower one.
- **Shared addresses.** No row is removed because two sales share an address. `listing_id` is the key. Units in the same building share an address and have different parcel numbers.
- **Campus area and city.** A campus area is the `university` column. A city is the `city` and `state` together.
- **Values** are as reported by the source in March 2026. They have not been checked against county records.

## Tools we used

- **AI coding agent:** Claude Code, with Claude Haiku 5.5.
- **Site:** plain HTML, CSS and JavaScript, with no libraries and no build step. Charts are drawn as SVG by the page's own script.
- **Fonts:** Fraunces for headings and Inter for body text, from Google Fonts.
- **Checking numbers:** the Python scripts in `scripts/`, which read the same CSV.
- **Hosting:** GitHub Pages, published by the GitHub Actions workflow in `.github/workflows/pages.yml`.

## Citation

College-town home sales dataset, version 1.0 (2026). University of Illinois-Deloitte Foundation Center for Business Emerging Technologies. Data collected March 2026.
