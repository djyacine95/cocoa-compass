# Cleaning Log (Milestone 1)

All cleaning happens in [`src/clean_data.py`](../src/clean_data.py); the raw file is never edited by hand. Re-run with `python src/clean_data.py`.

| # | Decision | Why | Effect |
|---|---|---|---|
| 1 | Convert `cocoa_percent` ("70%") to numeric `cocoa_pct`; add `cocoa_band` (<70%, 70–74%, 75%+) | Needed for correlation, plots and the chi-square test. Bands follow the natural break at the very common 70% and the craft "high cocoa" range | 46 text values → numbers 42–100 |
| 2 | Add `row_id` 1–2530 | `ref` repeats up to 10 times, so it cannot identify a row | Unique key for joins (e.g., tasting notes) |
| 3 | Parse `ingredients` with the pattern `^\s*(\d+)\s*-\s*(.+)$`, then make one yes/no column per code | Handles both `"5- B,S,C,V,L"` and `"5-B,S,C,V,Sa"`. The script checks that the leading count equals the number of codes, and stops on any unknown code | `n_ingredients` + 7 `has_*` flags; all 2,443 known lists parsed and verified |
| 4 | Keep the 87 bars with no ingredient list; leave their ingredient fields missing (`ingredients_clean` = "Unknown") | The rest of each review (rating, origin, cocoa %) is valid. Dropping them would lose 3.4% of the data for no reason. Imputing ingredients would invent facts | Excluded only from ingredient-specific analyses |
| 5 | Standardize place names into new `maker_country` / `bean_country` columns, plus ISO-3 codes and world regions (lookup in [`src/geo.py`](../src/geo.py)) | The map needs real countries, and split labels (Sao Tome vs Sao Tome & Principe) would divide one origin into several small groups | Bean origins 62 labels → 56 countries + Blend; maker locations 67 → 63 countries. Original columns kept untouched |
| 5a | Map U.S.-grown beans to the Oceania growing region | 32 of 33 such bars are Hawaiian (the other is labeled "Criollo Blend"); "North America" would misdescribe where the cacao grows | Region summaries and filters are geographically honest |
| 6 | Keep `Blend` as its own category (`is_blend`), excluded from country-level tests and the map | A blend has no single origin to place on a map, but blends are still real bars with real ratings | 156 bars used in overall stats, left out of country comparisons |
| 7 | Split tasting notes on commas, lower-case, trim spaces and stray punctuation, de-duplicate within a bar; save a long table | Makes notes countable ("Cocoa" and " cocoa" become one note) | 7,062 (bar, note) pairs, 966 distinct notes, in `tasting_notes.csv` |
| 8 | Keep extreme values, but flag them (`flag_extreme_cocoa` for <60% or ≥90% cocoa, 66 bars; `flag_low_rating` for ratings <2.0, 17 bars) | These are genuine bars, not entry errors (a 100% bar really is 100% cocoa). Removing them would hide the very bars that show what does *not* work | No rows removed |
| 9 | Add `is_high_rated` (rating ≥ 3.5) and `same_country` | 3.5 = "Highly Recommended" on the reviewer's own scale, so it is a meaningful cut-off, not an arbitrary one. `same_country` feeds the t-test | 977 high-rated bars (38.6%); 321 same-country bars |
| 10 | Validate the output automatically | Catches silent mistakes when the script is re-run | Asserts: 2,530 unique rows; cocoa 40–100; rating 1–5; years 2006–2021; every maker and non-blend origin has an ISO code; only expected columns contain missing values |

**Note on the same-country count:** in the raw labels 317 bars have identical maker and origin labels; after standardizing names (e.g., both Sao Tome spellings) the count is 321.

## Result

- `data/processed/chocolate_clean.csv`: 2,530 rows × 36 columns (10 raw + 26 derived)
- `data/processed/tasting_notes.csv`: 7,062 rows × 4 columns
- No rows dropped. Remaining missing values are intentional: ingredient fields for the 87 unlisted bars, and bean country/ISO for the 156 blends.
