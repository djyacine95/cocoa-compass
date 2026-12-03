# Text for the Canvas submission box

> Copy everything below the line into the assignment's text box.

---

**GitHub repository:** https://github.com/djyacine95/cocoa-compass

**Components I worked on:** I completed this project on my own, so I built every component:

- **Data retrieval & storage:** downloaded the Flavors of Cacao ratings (TidyTuesday 2022-01-18) and stored the raw CSV unmodified in `data/raw/`.
- **Data organization & cleaning:** `src/clean_data.py` and `src/geo.py` — numeric cocoa %, ingredient parsing with validation, place-name standardization with ISO codes and regions, tasting-note splitting, flags for extremes, automatic validation. Documented in `docs/data_dictionary.md`, `docs/quality_audit.md` and `docs/cleaning_log.md`.
- **Statistical analysis:** `src/stats_analysis.py` — descriptive statistics, Pearson/Spearman correlation with a quadratic fit, Welch t-tests (Bonferroni-corrected, with Mann-Whitney checks), chi-square with Cramér's V, one-way ANOVA / Welch ANOVA / Kruskal-Wallis / Tukey HSD, a robust multiple regression, and Fisher's exact tests with FDR correction for tasting notes (`results/statistical_results.md`).
- **Static visualization:** `src/visualizations.py` — 7 figures plus a model figure, colorblind-checked, with design rationale, accessibility check and bias critique in `docs/visualization_story.md`.
- **Interactive dashboard (pages/interface):** `src/build_dashboard.py` + `dashboard/template.html` → `dashboard/interactive_dashboard.html`, a self-contained offline page with linked filters, KPI cards, a clickable world map, charts and a sortable table (`docs/dashboard_guide.md`).
- **Optional ML extension:** `src/model.py` — baseline vs logistic regression vs random forest, permutation importance and a subgroup fairness check (`results/model_results.md`).
- **Report & presentation:** `report/final_report.md` (+ PDF) and `report/presentation_script.md`.

The commit history shows each milestone pushed separately. Everything can be rebuilt with the five scripts listed in the README.

**Note for Prof. Luo:** the main surprise was a null result — bean origin has no statistically significant effect on ratings (ANOVA p = 0.62), while recipe (vanilla, sweeteners) and cocoa % do.
