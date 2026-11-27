# Data Dictionary

**Dataset:** Chocolate Bar Ratings (Flavors of Cacao), TidyTuesday 2022, week 3 (2022-01-18)
**Source:** <https://github.com/rfordatascience/tidytuesday/tree/master/data/2022/2022-01-18>
**Original compiler:** Brady Brelinski, Manhattan Chocolate Society — <http://flavorsofcacao.com/chocolate_database.html>
**Scope:** 2,530 expert reviews of plain dark chocolate bars, reviewed 2006–2021. Ratings judge flavor only.

## Raw columns (`data/raw/chocolate.csv`)

| Column | Type | Description | Example |
|---|---|---|---|
| `ref` | int | Reference ID for the review batch. Higher numbers were entered later. **Not unique** (up to 10 bars share a value). | 2454 |
| `company_manufacturer` | text | Manufacturer (maker) name | Soma |
| `company_location` | text | Country (sometimes a region or city) where the maker is based | U.S.A. |
| `review_date` | int | Year the bar was reviewed | 2019 |
| `country_of_bean_origin` | text | Country or region where the cacao was grown; `Blend` when beans come from several origins | Tanzania |
| `specific_bean_origin_or_bar_name` | text | Farm, estate, region or bar name | Kokoa Kamili, batch 1 |
| `cocoa_percent` | text | Cocoa content with a percent sign | 76% |
| `ingredients` | text | Number of ingredients, a dash, then codes: **B** beans, **S** sugar, **S\*** other sweetener, **C** cocoa butter, **V** vanilla, **L** lecithin, **Sa** salt | 3- B,S,C |
| `most_memorable_characteristics` | text | Comma-separated tasting notes from the reviewer | rich cocoa, fatty, bready |
| `rating` | float | Expert rating. Scale: 1.0 Unpleasant, 2.0 Disappointing, 3.0 Recommended, 3.5 Highly Recommended, 4.0 Outstanding, 5.0 Elite (none in data) | 3.25 |

## Columns added by `src/clean_data.py` (`data/processed/chocolate_clean.csv`)

The ten raw columns are kept unchanged. These columns are added:

| Column | Type | Description |
|---|---|---|
| `row_id` | int | Unique row key, 1–2530 (replaces non-unique `ref` as a key) |
| `cocoa_pct` | float | `cocoa_percent` as a number (42–100) |
| `cocoa_band` | text | `<70%`, `70-74%`, `75%+` |
| `n_ingredients` | int / NA | Number of ingredients; NA for the 87 bars without an ingredient list |
| `has_beans`, `has_sugar`, `has_other_sweetener`, `has_cocoa_butter`, `has_vanilla`, `has_lecithin`, `has_salt` | bool / NA | One flag per ingredient code; NA when the list is missing |
| `ingredients_known` | bool | False for the 87 bars with no ingredient list |
| `ingredients_clean` | text | Ingredient string with consistent spacing (`3-B,S,C`), or `Unknown` |
| `maker_country` | text | Standardized maker country (e.g., Amsterdam → Netherlands, Scotland/Wales/U.K. → United Kingdom) |
| `maker_iso3` | text | ISO-3166 alpha-3 code of `maker_country` |
| `maker_region` | text | World region of the maker (Europe, North America, …) |
| `bean_country` | text / NA | Standardized bean-origin country (e.g., Sumatra → Indonesia); NA for `Blend` |
| `bean_iso3` | text / NA | ISO-3 code of `bean_country`, used by the map |
| `bean_region` | text | Growing region (Africa, Asia, Caribbean, Central America & Mexico, Oceania, South America) or `Blend`. U.S.-grown beans (Hawaii) are placed in Oceania |
| `is_blend` | bool | True when the origin is `Blend` (156 bars) |
| `same_country` | bool | True when the maker and the beans are from the same country (321 bars) |
| `notes_clean` | text | Tasting notes lower-cased, trimmed and de-duplicated |
| `n_notes` | int | Number of tasting notes for the bar |
| `is_high_rated` | bool | Rating ≥ 3.5 ("Highly Recommended" or better) |
| `flag_extreme_cocoa` | bool | Cocoa < 60% or ≥ 90% (kept, but flagged) |
| `flag_low_rating` | bool | Rating < 2.0 (kept, but flagged) |

## Long table (`data/processed/tasting_notes.csv`)

One row per (bar, tasting note): `row_id`, `note`, `rating`, `is_high_rated` — 7,062 rows, 966 distinct notes. Used for the flavor analysis and the dashboard's flavor chart.
