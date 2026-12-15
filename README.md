# Home Prices in College Towns USA (Declan's Site)

## What this site is for

**Question:** How do typical home prices compare across 18 college towns in the United States?

**Audience:** People deciding where to buy or rent near a university campus, such as students, university staff and families.

The home page shows the median sale price for each city as a bar chart, with a table of the same figures below it. Filters for campus area, city, year sold, bedrooms, price range and home features (garage, basement, fireplace) update the chart, the table and the key numbers. The filter settings are kept in the page address, so a copied link shows the same view.

## Live site

https://dpcolleran.github.io/DeclanNewRepository11-19/

## Data notes

- **The price scope: $10,000 to $5,000,000.** Sales below $10,000 or above $5,000,000 are left out as implausible prices, and both ends are included. That removes 71 of 35,442 sales: 40 under $10,000 (including one at $0) and 31 over $5,000,000. Every number on the site uses only the sales in this range, and the price filter cannot widen it.
- **Median sale price** (key numbers, chart and table): the median `sale_price` of the sales that pass the price scope and every filter the visitor has set. With an even number of sales it is the average of the two middle prices, rounded to the dollar. The page computes it from `data/college_town_home_sales.csv` in the browser each time it loads.
- **Number of sales** (key numbers) and **Sales counted** (table): the number of sales that pass the price scope and the filters.
- **Filters:**
  - *Campus area* is the `university` column, which assigns each sale to its nearest campus.
  - *City* is `city` and `state` together, such as "Ann Arbor, MI."
  - *Year sold* is the year of `sale_date`. Sales with a blank `sale_date` appear only when "All years" is chosen. The 2026 figures are partial, because the data was collected in March 2026. The count next to each year counts sales in the price scope, whatever the other filters.
  - *Bedrooms* lists every value in the data exactly as recorded, including the implausible values 30, 31 and 34.
  - *Garage, basement and fireplace*: Yes and No are the recorded 1 and 0. A blank value (not reported) is Unknown, not No.
- **Shared links:** each filter that is not set to its default is written into the page address, for example `?campus=Purdue%20University&beds=3&year=2024`. Opening that address restores the same filters.
- These medians can differ from the description sheet's table, which leaves out only sales under $1,000 and keeps sales above $5,000,000. Under this site's price scope, Ann Arbor's median is $572,000.

## Tools we used

- **AI coding agent:** Claude Code.
- **Site:** plain HTML, CSS and JavaScript, with no libraries. The chart is drawn as SVG by the page's own script.
- **Checking numbers:** the medians and sales counts were checked against a separate query on `data/college_town_home_sales.sqlite`. `scripts/check_filters.py` recomputes the key numbers for three filter combinations from the CSV, with Python's standard library only, so you can compare them with the page.
- **Hosting:** GitHub Pages, published by the GitHub Actions workflow in `.github/workflows/pages.yml`.

## Citation

College-town home sales dataset, version 1.0 (2026). University of Illinois-Deloitte Foundation Center for Business Emerging Technologies. Data collected March 2026.
