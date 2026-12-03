# Cocoa Compass: What Makes Craft Dark Chocolate Great?

**Final Project Report — End-to-End Data Analysis**
**Author:** Yacine Djeddi (sole author) · **Instructor:** Prof. Frank Luo · **Date:** December 2026
**Repository:** <https://github.com/djyacine95/cocoa-compass>

---

## 1. Executive summary

**Goal.** Find out what separates a great bar of plain dark chocolate from an average one, using 2,530 expert reviews from the *Flavors of Cacao* database (2006–2021).

**Approach.** Prepare → Analyze → Visualize → Predict → Evaluate Responsibly: a reproducible cleaning pipeline, nine statistical analyses, eight static figures, an offline interactive dashboard, and an optional classification model, followed by a bias and ethics review.

**Key findings.**

1. **Most bars are good, few are great.** The average rating is 3.20 on a 1–5 scale; 39% of bars reach "highly recommended" (≥ 3.5) and none score above 4.0.
2. **The recipe matters more than the origin.** Bars with **vanilla** average 3.03 vs 3.24 without (Cohen's d = −0.49); non-sugar sweeteners carry a similar penalty. Simple bean-and-sugar recipes score best.
3. **Cocoa has a sweet spot around 70%.** The relationship is an arch: ratings peak near 69–70% and fall sharply for very dark bars (85%+ average 2.80).
4. **Bean origin barely matters.** Across the 21 origins with ≥ 30 reviews, average ratings are statistically indistinguishable (ANOVA p = 0.62, Kruskal-Wallis p = 0.87; origin explains 0.8% of the variation).
5. **Ratings have risen over time**, from 3.07 (2006–2010) to 3.24 (2017–2021), and this largely tracks makers dropping vanilla (72% of bars in 2006 → 1% in 2021).
6. **Measurable features explain little.** A regression with every factor explains about 7% of rating variation, and the best model predicts a ≥ 3.5 bar only modestly better than chance (ROC AUC 0.61). What makes chocolate great — bean quality, fermentation, roasting, the maker's skill — is not in the data.

**Recommendation (for a curious buyer).** Pick a bar of roughly 68–74% cocoa with a short ingredient list (beans, sugar, maybe cocoa butter) and no vanilla; do not pay extra just for an exotic origin on the label. Look for makers whose bars are described as *complex, rich, creamy* or *fruity*.

---

## 2. Data

| Item | Detail |
|---|---|
| Dataset | Chocolate Bar Ratings, TidyTuesday 2022 week 3 (2022-01-18) |
| Source URL | <https://github.com/rfordatascience/tidytuesday/tree/master/data/2022/2022-01-18> |
| Original compiler | Brady Brelinski, Manhattan Chocolate Society (*Flavors of Cacao*) |
| Size | 2,530 rows × 10 columns; 580 makers; 62 bean-origin labels; reviews 2006–2021 |
| Unit | One reviewed bar |
| Target | `rating`, 1–5 scale (flavor only), 12 distinct values from 1.0 to 4.0 |

Full column definitions: [`docs/data_dictionary.md`](../docs/data_dictionary.md). Initial audit: [`docs/quality_audit.md`](../docs/quality_audit.md).

---

## 3. Data preparation

The raw CSV is stored untouched in `data/raw/`; all changes happen in [`src/clean_data.py`](../src/clean_data.py), which writes `data/processed/chocolate_clean.csv` (2,530 × 36) and a long table of tasting notes (7,062 rows). Every decision is logged with its reason in [`docs/cleaning_log.md`](../docs/cleaning_log.md). Highlights:

| Problem found in the audit | Decision | Why |
|---|---|---|
| `cocoa_percent` stored as text ("70%") | Converted to numeric `cocoa_pct`; added `cocoa_band` | Needed for correlation, plots, and the chi-square test |
| `ref` repeats up to 10× | Added unique `row_id` | `ref` is a batch id, not a bar id |
| Ingredients formatted two ways (`"5- B,S,C,V,L"` vs `"5-B,S,C,V,Sa"`) | Parsed with a tolerant pattern into a count + 7 yes/no columns; the script checks the count matches the codes | Makes ingredients analyzable; validation catches parse errors |
| 87 bars (3.4%) with no ingredient list | **Kept**; ingredient fields left missing | The rest of each review is valid; imputing would invent recipes |
| Mixed place labels (Sao Tome vs Sao Tome & Principe; Sumatra; Amsterdam; Scotland/Wales) | Standardized into new country columns + ISO-3 codes + regions; originals kept | Needed for the map and to avoid splitting one origin into several |
| U.S.-grown beans (32 of 33 Hawaiian) | Placed in the Oceania growing region | "North America" would misdescribe where the cacao grows |
| "Blend" origin (156 bars) | Kept as its own category, excluded from country tests and the map | A blend has no single origin |
| Free-text tasting notes | Split, lower-cased, trimmed, de-duplicated | Makes notes countable |
| Extreme values (100% cocoa bars, ratings of 1.0) | **Kept but flagged** | Genuine bars, not errors — they show what does not work |

**Validation.** The script fails if any of these break: 2,530 unique rows; cocoa 40–100; ratings 1–5; years 2006–2021; every maker and non-blend origin has an ISO code; only intentionally missing columns contain gaps. No rows were dropped.

---

## 4. Exploratory and statistical analysis

All tests use α = 0.05 and are produced by [`src/stats_analysis.py`](../src/stats_analysis.py); full output with assumption checks is in [`results/statistical_results.md`](../results/statistical_results.md).

### 4.1 Descriptive statistics

| Variable | Mean | Median | SD | Min | Max |
|---|---|---|---|---|---|
| Rating | 3.20 | 3.25 | 0.45 | 1.0 | 4.0 |
| Cocoa % | 71.6 | 70 | 5.6 | 42 | 100 |
| Ingredients | 3.0 | 3 | 0.9 | 1 | 6 |
| Review year | 2014 | 2015 | 4.0 | 2006 | 2021 |

Ratings are left-skewed (skew −0.61): 97% fall between 2.5 and 4.0. 45% of bars come from U.S. makers; five origins (Venezuela, Peru, Dominican Republic, Ecuador, Madagascar) account for 44% of reviews.

### 4.2 Inferential tests

| Question | Test | Result | Effect size | Verdict |
|---|---|---|---|---|
| Does cocoa % go with rating? | Pearson & Spearman correlation; quadratic fit | r = −0.15, ρ = −0.11, both p < 0.001; quadratic peak ≈ 69% | r² = 0.02 (quadratic R² = 0.06) | Significant but weak; curved, not linear |
| Bars made in the beans' own country vs others | Welch t-test (+ Mann-Whitney) | 3.12 vs 3.22, p = 0.001 (Bonferroni) | d = −0.23 (small) | Significant, small |
| Vanilla vs no vanilla | Welch t-test | 3.03 vs 3.24, p < 0.001 | d = −0.49 (≈ medium) | Significant, clearest ingredient effect |
| Lecithin vs none | Welch t-test | 3.15 vs 3.23, p = 0.007 | d = −0.17 (negligible) | Significant but tiny |
| Added cocoa butter vs none | Welch t-test | 3.21 vs 3.21, p = 1.0 | d ≈ 0 | No difference |
| Share ≥ 3.5 across cocoa bands | Chi-square test of independence | 42% (70–74%) vs 39% (< 70%) vs 30% (75%+); χ²(2) = 29.8, p < 0.001 | Cramér's V = 0.11 | Significant, weak |
| Rating across 21 origins (n ≥ 30) | One-way ANOVA, Welch ANOVA, Kruskal-Wallis, Tukey HSD | F = 0.87, p = 0.62; Welch p = 0.57; KW p = 0.87; 0 of 210 Tukey pairs differ | η² = 0.008 | **Not significant** |
| Change over time | Spearman; Welch t (2006–10 vs 2017–21) | ρ = 0.08, p < 0.001; 3.07 → 3.24, p < 0.001 | +0.013 points/year | Significant, small |
| All factors together | OLS regression, robust (HC3) errors | Vanilla, non-sugar sweetener, distance from 70%, same-country and U.S. maker remain significant; lecithin, salt, cocoa butter, year and region do not | R² = 0.067 | Recipe effects survive controls |
| Which tasting notes go with ≥ 3.5? | Fisher's exact test per note, Benjamini-Hochberg FDR | 30 of 58 frequent notes significant | Odds ratios | "Complex", "rich", "creamy" ↑; "off", "bitter", "metallic", "vanilla" ↓ |

**Interpretation in plain language.**

- **Recipe beats geography.** The two clearest effects are about what goes into the bar: vanilla and non-sugar sweeteners lower ratings even after accounting for year, cocoa, region and maker location. Lecithin looks harmful on its own, but the effect disappears once vanilla and era are controlled for — a reminder to test associations together, not one by one.
- **The null result on origin is a finding, not a failure.** Despite how chocolate is marketed, a Madagascar bar is not reliably better than a Ghana bar; every origin's confidence interval overlaps the overall average. (A non-significant result does not prove there is no effect: the intervals still allow differences of about ±0.15 points.)
- **Why do same-country bars score lower?** These are mostly bars made by companies in producing countries (Ecuador 56, Venezuela 31, Colombia 26, Brazil 24, Peru 23) plus Hawaiian bars from U.S. makers. The gap is small (0.1 points) and could reflect access to equipment, the reviewer's familiarity with certain styles, or which makers submit bars.
- **Statistical vs practical significance.** With 2,500 bars, small differences become significant. Most effects here are a tenth to a fifth of a rating point; only vanilla, sweeteners and very high cocoa move ratings by 0.2–0.4 points.
- **The time trend is partly a recipe trend.** Year is no longer significant in the regression once ingredients are included, and vanilla nearly vanished from reviewed bars over the period.

---

## 5. Visualization story

Eight figures in [`figures/`](../figures) (PNG at 300 dpi and PDF), generated by [`src/visualizations.py`](../src/visualizations.py) and [`src/model.py`](../src/model.py). Design rationale, accessibility check and a per-chart bias critique are in [`docs/visualization_story.md`](../docs/visualization_story.md).

**Act 1 — The overall picture.**

![Bar chart of the number of bars at each of the 12 rating values; most bars are rated 3.0 to 3.5 and none above 4.0](../figures/fig1_rating_distribution.png)

*Fig 1. Bars at each rating value, split at the "highly recommended" 3.5 cut-off. A bar chart rather than a histogram because the ratings are discrete.*

**Act 2 — What predicts a good bar?**

![Scatter plot of cocoa percentage against rating with binned averages and a curved trend peaking near 69 percent](../figures/fig2_cocoa_vs_rating.png)

*Fig 2. Ratings peak around 70% cocoa and fall for very dark bars.*

![Dot plot with confidence intervals of the average rating for 21 bean origins; all intervals overlap the overall average of 3.21](../figures/fig3_origin_ratings.png)

*Fig 3. Where the beans grew barely changes the rating. Note the zoomed x-axis (starts at 2.9).*

![Dumbbell chart comparing average rating with and without each ingredient; vanilla and non-sugar sweeteners show the largest drops](../figures/fig4_ingredients.png)

*Fig 4. Simpler recipes score higher; vanilla is the biggest penalty.*

![Three stacked panels by year: average rating rising from 3.00 to 3.32, share of bars with vanilla falling from 72 percent to 1 percent, and number of reviews per year](../figures/fig5_ratings_over_time.png)

*Fig 5. Ratings rose as makers dropped vanilla. Three panels with a shared axis instead of a misleading dual-axis chart.*

![World map of average rating by bean origin, showing cacao origins in a band around the equator with similar shades of blue](../figures/fig7_origin_map.png)

*Fig 7 (bonus). Cacao comes from a narrow equatorial belt, and quality is spread across it.*

**Act 3 — What does a great bar taste like?**

![Diverging bar chart of tasting notes: complex, smooth, rich and creamy go with high ratings; off notes, pungent, hammy, rubbery, bitter, metallic and vanilla go with low ratings](../figures/fig6_tasting_notes.png)

*Fig 6. Notes most associated with high and low ratings (odds ratio, log scale).*

**Accessibility.** Blue/orange palette verified with a colorblind (CVD) simulation validator (worst-case ΔE 26.6, target ≥ 8); single-hue map scale; markers, direct labels and position back up every color; action titles, labeled axes and source lines on every chart; alt text above.

---

## 6. Interactive dashboard

[`dashboard/interactive_dashboard.html`](../dashboard/interactive_dashboard.html) is a single self-contained file (plotly.js, the data and the map outlines are embedded), so it opens offline by double-click. Details: [`docs/dashboard_guide.md`](../docs/dashboard_guide.md).

- **Filters:** cocoa % and year range sliders, bean origin, growing region, maker location, and ingredient options (lecithin, vanilla, cocoa butter, number of ingredients), plus *Reset*.
- **Linked views:** KPI cards (with differences from the full dataset), a clickable world map, a cocoa-vs-rating scatter with per-bar tooltips, top tasting notes, rating by year (selection vs all bars), rating distribution, and a sortable table.
- **What interaction adds:** readers can test the report's claims themselves (vanilla → average 3.03; 85%+ cocoa → 2.80; switching origins barely moves the KPIs), drill down to individual bars and their tasting notes, and see the sample size behind every number.
- **Accessibility:** native, labeled, keyboard-reachable controls; live-updating KPIs announced to screen readers; a table view of the same data; responsive layout down to phone width.

---

## 7. Bias and ethical considerations

**Where the data comes from.**

- **One palate.** Every rating comes from one reviewing organization. The data measures *this reviewer's* taste — which may favor certain styles (fruity, complex, minimal-ingredient craft bars) — not consumers' preferences in general. "Great" in this report means "rated highly by Flavors of Cacao".
- **Selection bias.** Bars were bought or submitted, not sampled at random. The database covers plain dark craft chocolate; mass-market, milk and flavored bars are almost absent, so none of these findings apply to them.
- **Geographic imbalance.** 45% of bars come from U.S. makers and 44% of reviews from five origins. Averages for small groups (an origin with 30 bars, a maker country with 5) are noisy; this is why tests were restricted to groups with ≥ 30 bars and the dashboard grays out origins with < 3 bars.
- **Measurement issues.** The 1–5 scale is used as 1–4 in practice, with only 12 values, which compresses differences. The scale or the reviewer's standards may have drifted over 16 years — the upward trend cannot be separated from that.
- **Missing and messy labels.** 87 bars lack ingredient lists; "Blend" origins cannot be placed on a map; I made judgment calls merging labels (e.g., Sumatra → Indonesia, Hawaii in Oceania), which are documented and reversible in code.
- **Circularity in tasting notes.** The same person writes the notes and the rating, so the notes analysis shows how the reviewer *explains* scores rather than independent causes. Notes were excluded from the ML model to avoid leakage.

**How the analysis could mislead.**

- **Correlation is not causation.** Vanilla's penalty may partly reflect the kind of maker (older, larger, more commercial) that used vanilla, not the vanilla itself. The regression controls for measured confounders only.
- **Multiple testing.** Running many tests inflates false positives; I used Bonferroni correction for the t-tests and FDR correction for the 58 tasting notes.
- **Chart choices.** The origin chart's x-axis starts at 2.9 to make the intervals visible, which exaggerates differences; the caption states that all differences are < 0.16 points. The year chart shows sample sizes so thin years are not over-read.

**Fairness and ethics.**

- **Real businesses are named.** The dataset identifies 580 small companies. I analyze patterns across groups and avoid ranking or judging individual makers; one reviewer's scores are not a verdict on a company.
- **Producing countries.** The finding that bars made in cacao-growing countries score slightly lower could be read as a judgment on those producers. The gap is small, the group is small and mixed, and the reviewer's palate was shaped largely by U.S./European craft styles — so I present it as a feature of this dataset, not of the producers.
- **Model fairness.** The model's recall and AUC were checked for U.S. vs non-U.S. makers, same-country bars, and early vs recent reviews (Section 8). Performance differs across groups (e.g., AUC 0.57 for U.S. makers vs 0.64 for non-U.S.), and the model is too weak to be used for any decision about a maker.
- **What is not measured.** Ratings ignore ethical sourcing, farmer pay, organic status and health — all things a buyer may care about more than flavor.

---

## 8. Optional ML extension

[`src/model.py`](../src/model.py) · full results in [`results/model_results.md`](../results/model_results.md)

**Task:** predict whether a bar is rated ≥ 3.5 using only information known before tasting (cocoa %, ingredients, regions, U.S. maker, same-country, year). Stratified 75/25 split, 5-fold CV, `random_state = 42`, balanced class weights.

| Model | Accuracy | Balanced acc. | Precision | Recall | F1 | Test ROC AUC | CV ROC AUC |
|---|---|---|---|---|---|---|---|
| Baseline (always "not high") | 0.615 | 0.500 | 0.00 | 0.00 | 0.00 | 0.50 | 0.50 |
| Logistic regression | 0.550 | 0.564 | 0.44 | 0.63 | 0.52 | 0.59 | 0.59 ± 0.02 |
| **Random forest** | 0.570 | 0.582 | 0.46 | 0.63 | 0.53 | **0.61** | 0.61 ± 0.02 |

- The baseline looks most "accurate" (61.5%) only because it never predicts a good bar — a clear example of why accuracy is the wrong metric for imbalanced classes.
- The random forest finds 63% of high-rated bars but is right only 46% of the time when it predicts one; AUC 0.61 means weak but real signal.
- **Most important features** (permutation importance): review year, vanilla, distance from 70% cocoa, then growing region — consistent with the statistics.

![Horizontal bar chart of permutation importance; review year, vanilla and distance from 70 percent cocoa matter most](../figures/fig8_model_importance.png)

*Fig 8. What the random forest relies on.*

**Conclusion:** the model confirms the statistical story and shows its limit — recipe and context features alone cannot predict greatness.

---

## 9. Conclusions

1. **Keep it simple:** bars made from beans and sugar (with or without cocoa butter) score highest; vanilla and alternative sweeteners are the clearest negatives.
2. **Aim for about 70%:** the sweet spot is roughly 68–74% cocoa (average 3.24); very dark bars (85%+) average 2.80.
3. **Don't buy the origin story:** the country of origin on the wrapper tells you almost nothing about how the bar will be rated.
4. **Craft is the missing variable:** together the measurable features explain ~7% of the variation in ratings. Fermentation, roasting, conching and the maker's skill — not in this dataset — are where greatness comes from. A future project could add maker-level data (bean-to-bar vs not, batch size, roasting style) or ratings from other reviewers.

## 10. What I learned

- Cleaning decisions (like what counts as a country) change results, so documenting them in code is part of the analysis, not a chore.
- A non-significant result (origin) can be the most interesting finding, and should be reported with its uncertainty.
- Testing factors together (regression) can overturn single-variable conclusions (lecithin, year).
- Accessibility is checkable: running a colorblind validator and adding direct labels made the charts better for everyone.
- Accuracy alone can hide a useless model; baselines and balanced metrics matter.

---

## References

- Brelinski, B. *Flavors of Cacao Chocolate Database*. Manhattan Chocolate Society. <http://flavorsofcacao.com/chocolate_database.html>
- R for Data Science Online Learning Community (2022). *TidyTuesday: Chocolate Bar Ratings (2022-01-18)*. <https://github.com/rfordatascience/tidytuesday/tree/master/data/2022/2022-01-18>
- Natural Earth. *1:110m Cultural Vectors — Admin 0 Countries* (public domain). <https://www.naturalearthdata.com/>
- Software: Python, pandas, NumPy, SciPy, statsmodels, scikit-learn, matplotlib, Plotly.

## Appendix: reproducing everything

```bash
pip install -r requirements.txt
python src/clean_data.py        # data/processed/
python src/stats_analysis.py    # results/statistical_results.md
python src/visualizations.py    # figures/fig1–fig7
python src/model.py             # results/model_results.md, figures/fig8
python src/build_dashboard.py   # dashboard/interactive_dashboard.html
```
