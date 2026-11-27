# Milestone 0 — Dataset Selection & Initial Quality Audit

**Dataset:** Chocolate Bar Ratings (Flavors of Cacao), via TidyTuesday 2022-01-18
**URL:** <https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2022/2022-01-18/chocolate.csv>
**Why this dataset:** it is small enough to clean thoroughly, mixes numeric, categorical, geographic and free-text fields, and asks a question anyone can relate to: what makes a chocolate bar great?

The column-by-column description is in [`data_dictionary.md`](data_dictionary.md).

## Size and types

| Check | Result |
|---|---|
| Rows × columns | 2,530 × 10 |
| Numeric columns | 3 (`ref`, `review_date`, `rating`) |
| Text columns | 7 |
| Fully duplicated rows | 0 (0 even when `ref` is ignored) |
| Missing values | `ingredients`: 87 (3.4%). All other columns complete |

## Distinct values

| Column | Distinct |
|---|---|
| `company_manufacturer` | 580 |
| `company_location` | 67 |
| `country_of_bean_origin` | 62 |
| `specific_bean_origin_or_bar_name` | 1,605 |
| `cocoa_percent` | 46 |
| `ingredients` | 21 |
| `review_date` | 16 (2006–2021) |
| `rating` | 12 |

## Value ranges

- `rating`: mean 3.20, median 3.25, SD 0.45, min 1.0, max 4.0. Only 12 discrete values (steps of 0.25). Nothing above 4.0 even though the scale goes to 5.
- `cocoa_percent`: 42%–100%, median 70%; 21 bars are 100% cocoa.
- Reviews per year range from 62 (2006) to 284 (2015); 2020 has only 81.

## Problems found

1. **`cocoa_percent` is text** with a `%` sign, so it cannot be analyzed as a number.
2. **`ref` is not a key.** It repeats up to 10 times (it identifies a review batch, not a bar).
3. **Inconsistent `ingredients` format:** `"5- B,S,C,V,L"` vs `"5-B,S,C,V,Sa"`. 87 values are missing.
4. **"Blend" is not a country:** 156 bars (6.2%) list `Blend` as the bean origin.
5. **Overlapping or non-country place labels:**
   - Bean origins: `Sao Tome`, `Principe` and `Sao Tome & Principe`; `Trinidad` and `Tobago`; islands `Sumatra` and `Sulawesi` (Indonesia); `Burma` (Myanmar).
   - Maker locations: a city (`Amsterdam`) and U.K. nations (`Scotland`, `Wales`) alongside `U.K.`.
   - `Congo` and `DR Congo` are two different countries; both are kept but given full names to avoid confusion.
6. **Rating scale is compressed:** 97% of ratings fall between 2.5 and 4.0, which limits how much any single factor can move them.
7. **Sample imbalance:** 44.9% of bars are from U.S. makers; five origins (Venezuela, Peru, Dominican Republic, Ecuador, Madagascar) make up 44% of the reviews.
8. **Free-text tasting notes** need splitting and normalizing before they can be counted (966 distinct notes after cleaning).

Each problem is resolved, with its justification, in [`cleaning_log.md`](cleaning_log.md).
