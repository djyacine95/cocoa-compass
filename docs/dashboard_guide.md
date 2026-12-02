# Milestone 3 — Interactive Dashboard

**File:** [`dashboard/interactive_dashboard.html`](../dashboard/interactive_dashboard.html) — download it and double-click; it opens in any modern browser, needs no internet connection and no Python.
**Rebuild:** `python src/build_dashboard.py` (layout and logic live in [`dashboard/template.html`](../dashboard/template.html)).

## What is on the page

| Area | What it shows | Interactions |
|---|---|---|
| **Filters** (left) | Cocoa % range, review-year range, bean origin, bean-growing region, maker location, ingredients (lecithin, vanilla, added cocoa butter: any / with / without; number of ingredients) | Sliders, drop-downs and checkboxes; every chart updates instantly. **Reset all filters** button. Active filters are listed as chips above the KPIs. |
| **KPI cards** | Number of bars, average rating, % highly recommended (≥ 3.5), average cocoa %, number of makers | Each card shows the difference from the full dataset (e.g., "−0.16 vs all bars"). |
| **World map** | Average rating by bean origin, single-hue blue scale with a fixed 2.9–3.5 range so colors mean the same thing under every filter | Hover: country, average, number of bars, % highly recommended. **Click a country to filter by it** (click again to clear). Islands too small for the outlines (São Tomé, Grenada, Saint Lucia, …) and Hawaii are shown as dots. |
| **Cocoa % vs rating** | Every bar as a jittered dot plus an orange line of the average rating per cocoa range | Hover: maker, bar name, origin, cocoa %, rating, year, tasting notes. Drag to zoom, double-click to reset. |
| **Most common tasting notes** | Top 12 notes in the selection, with the average rating of bars using each note | Hover: count, average, % highly recommended. |
| **Rating by year** | Selection (blue) against all bars (gray); point size = number of reviews | Hover for exact values. |
| **Rating distribution** | Count of bars at each rating value; orange = ≥ 3.5 | Hover for counts. |
| **Table** | The bars behind the charts (first 200), with notes | Click or press Enter on a column heading to sort. Doubles as an accessible, non-visual view of the data. |
| **About the data** | Rating scale, sample caveats and cleaning summary | Opens as a dialog (Esc closes). |

## What interaction adds beyond the static charts

- **Questions the static story cannot answer one by one.** "How do 2-ingredient bars from Madagascar compare to the rest?" is three clicks, instead of a new chart.
- **Checking the claims in the report.** Set vanilla to *With* and the average drops to 3.03 (−0.16) and the share of highly recommended bars to 27%; set cocoa to 85%+ and the average falls to 2.80. Picking origins one at a time shows how little the KPIs move — the ANOVA's null result, felt directly.
- **Details on demand.** Hovering a dot reveals the specific bar and its tasting notes, linking the numbers back to real chocolate.
- **Honest about sample size.** KPI cards show how many bars are behind every number, the map hides origins with fewer than 3 bars in the selection, and the year chart sizes points by sample size, so users notice when a filter leaves too little data.

## Design and accessibility

- Same colorblind-checked blue/orange palette as the static figures; sequential single-hue map; color is backed by position, labels or a legend everywhere.
- All controls are native HTML elements with labels, reachable by keyboard, with a visible focus ring; KPI region uses `aria-live` so screen readers hear updates.
- The table offers the same information without needing to read a chart.
- Responsive: the filter panel moves above the charts on narrow screens (tested at 400 px wide).
- Fully offline: plotly.js, the data and the map outlines are embedded in the file, so nothing is fetched from the internet (verified in a headless browser: zero external requests).

## Testing done so far (by the author)

Before peer testing, I ran through the dashboard in a headless Chrome browser and fixed what I found:

| Issue found | Change made |
|---|---|
| Plotly tried to download its world map from a CDN, so the map failed offline | Map now uses embedded Natural Earth outlines; Plotly's base map is disabled and stubbed |
| A filter combination with no matching bars left blank, confusing charts | Added an empty-state message in the notes chart and the table ("No bars match… press Reset") |
| U.S.-grown beans colored the whole United States, implying mainland cacao | U.S. origin drawn as a dot on Hawaii, with "(Hawaii)" in the tooltip |
| Small island origins vanished from the map | Added dot markers for 7 island nations |
| Map colors shifted meaning as filters changed | Fixed color range 2.9–3.5 instead of auto-scaling |
| Charts only, no way to see raw bars | Added the sortable table |

## Peer usability feedback

> **To complete before submission:** have at least three classmates use the dashboard (5–10 minutes each, ideally while thinking aloud), then fill in this table with what they actually said and what you changed. Suggested tasks to give them:
> 1. Find the average rating of bars with 85% cocoa or more.
> 2. Which bean origin has the highest average rating? How many bars is that based on?
> 3. Do bars with vanilla score higher or lower than bars without?
> 4. Find one bar from Madagascar rated 4.0 and read its tasting notes.

| Tester | Task(s) that were hard | Feedback (their words) | Change made / planned |
|---|---|---|---|
| Peer 1 | | | |
| Peer 2 | | | |
| Peer 3 | | | |

**Revision plan** (fill in from the feedback above; ideas already noted):
- A "compare two selections" mode (e.g., Madagascar vs Venezuela side by side)
- A search box for maker names
- Optional dark mode
