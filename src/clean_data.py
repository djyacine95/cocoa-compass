"""Reproducible cleaning pipeline for the Flavors of Cacao ratings.

Reads   data/raw/chocolate.csv          (never modified)
Writes  data/processed/chocolate_clean.csv   one row per reviewed bar
        data/processed/tasting_notes.csv     one row per (bar, tasting note)

Every step below matches a numbered decision in docs/cleaning_log.md.

Usage:
    python src/clean_data.py
"""

from pathlib import Path
import re

import numpy as np
import pandas as pd

from geo import COUNTRY_INFO, RENAME

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "chocolate.csv"
OUT_DIR = ROOT / "data" / "processed"

# Ingredient codes used by Flavors of Cacao -> readable column names
INGREDIENT_CODES = {
    "B": "has_beans",
    "S": "has_sugar",
    "S*": "has_other_sweetener",
    "C": "has_cocoa_butter",
    "V": "has_vanilla",
    "L": "has_lecithin",
    "Sa": "has_salt",
}

INGREDIENT_PATTERN = re.compile(r"^\s*(\d+)\s*-\s*(.+?)\s*$")


def parse_ingredients(value):
    """Turn strings like '5- B,S,C,V,L' or '5-B,S,C,V,Sa' into (count, codes).

    The pattern tolerates the inconsistent space after the dash.
    Returns (np.nan, []) for missing values.
    """
    if pd.isna(value):
        return np.nan, []
    match = INGREDIENT_PATTERN.match(str(value))
    if not match:
        raise ValueError(f"Unrecognised ingredients string: {value!r}")
    count = int(match.group(1))
    codes = [c.strip() for c in match.group(2).split(",") if c.strip()]
    unknown = set(codes) - set(INGREDIENT_CODES)
    if unknown:
        raise ValueError(f"Unknown ingredient codes {unknown} in {value!r}")
    return count, codes


def standard_country(label):
    """Map a raw place label to a standard country name (None for 'Blend')."""
    if label == "Blend":
        return None
    return RENAME.get(label, label)


def cocoa_band(pct):
    if pct < 70:
        return "<70%"
    if pct < 75:
        return "70-74%"
    return "75%+"


def clean(raw: pd.DataFrame):
    df = raw.copy()

    # 1. Numeric cocoa percentage ("70%" -> 70.0) and a banded version.
    df["cocoa_pct"] = df["cocoa_percent"].str.rstrip("%").astype(float)
    df["cocoa_band"] = df["cocoa_pct"].apply(cocoa_band)

    # 2. Our own unique key, because `ref` repeats (it is a batch id).
    df.insert(0, "row_id", np.arange(1, len(df) + 1))

    # 3. Parse ingredients into a count plus one yes/no column per code.
    parsed = df["ingredients"].apply(parse_ingredients)
    df["n_ingredients"] = parsed.str[0].astype("Int64")
    for code, col in INGREDIENT_CODES.items():
        flags = parsed.apply(lambda p, c=code: c in p[1])
        # 4. Missing ingredient lists stay missing (<NA>) in the flag columns,
        #    so they are excluded automatically from ingredient analyses.
        df[col] = flags.where(df["ingredients"].notna()).astype("boolean")
    df["ingredients_known"] = df["ingredients"].notna()
    df["ingredients_clean"] = df["ingredients"].fillna("Unknown").str.replace(
        r"\s*-\s*", "-", regex=True
    )

    # 5. Standardise place names; original columns stay untouched.
    df["maker_country"] = df["company_location"].apply(standard_country)
    df["bean_country"] = df["country_of_bean_origin"].apply(standard_country)
    df["maker_iso3"] = df["maker_country"].map(lambda c: COUNTRY_INFO[c][0])
    df["maker_region"] = df["maker_country"].map(lambda c: COUNTRY_INFO[c][1])
    df["bean_iso3"] = df["bean_country"].map(
        lambda c: COUNTRY_INFO[c][0] if isinstance(c, str) else None
    )
    df["bean_region"] = df["bean_country"].map(
        lambda c: COUNTRY_INFO[c][1] if isinstance(c, str) else "Blend"
    )
    # 32 of the 33 U.S.-grown bars are from Hawaii (the other is a "Criollo
    # Blend"), so as a growing region they belong with the Pacific islands.
    df.loc[df["bean_country"].eq("United States"), "bean_region"] = "Oceania"

    # 6. "Blend" is kept as its own category, flagged so it can be excluded
    #    from country-level comparisons and the map.
    df["is_blend"] = df["country_of_bean_origin"].eq("Blend")
    df["same_country"] = (df["maker_country"] == df["bean_country"]) & ~df["is_blend"]

    # 7. Tasting notes: lower-case, trimmed, de-duplicated within a bar.
    def split_notes(text):
        seen = []
        for note in str(text).lower().split(","):
            note = re.sub(r"\s+", " ", note).strip(" .;")
            if note and note not in seen:
                seen.append(note)
        return seen

    df["notes_list"] = df["most_memorable_characteristics"].apply(split_notes)
    df["n_notes"] = df["notes_list"].str.len()

    # 8. Keep extremes, but flag them for transparency.
    df["is_high_rated"] = df["rating"] >= 3.5
    df["flag_extreme_cocoa"] = (df["cocoa_pct"] >= 90) | (df["cocoa_pct"] < 60)
    df["flag_low_rating"] = df["rating"] < 2.0

    notes = (
        df[["row_id", "notes_list", "rating", "is_high_rated"]]
        .explode("notes_list")
        .rename(columns={"notes_list": "note"})
        .dropna(subset=["note"])
        .reset_index(drop=True)
    )
    df["notes_clean"] = df["notes_list"].str.join(", ")
    df = df.drop(columns=["notes_list"])
    return df, notes


def validate(df: pd.DataFrame, notes: pd.DataFrame) -> None:
    """9. Fail loudly if the output does not look the way we expect."""
    assert df["row_id"].is_unique
    assert len(df) == 2530, len(df)
    assert df["cocoa_pct"].between(40, 100).all()
    assert df["rating"].between(1, 5).all()
    assert df["review_date"].between(2006, 2021).all()
    assert df["maker_iso3"].notna().all()
    assert df.loc[~df["is_blend"], "bean_iso3"].notna().all()
    # the only columns allowed to have missing values
    allowed_missing = {"n_ingredients", "bean_country", "bean_iso3", "ingredients"}
    allowed_missing |= set(INGREDIENT_CODES.values())
    missing = set(df.columns[df.isna().any()])
    assert missing <= allowed_missing, missing - allowed_missing
    assert (df["n_ingredients"].dropna() >= 1).all()
    # count in the string should equal the number of codes listed
    counted = df[INGREDIENT_CODES.values()].sum(axis=1)
    known = df["ingredients_known"]
    assert (counted[known] == df.loc[known, "n_ingredients"]).all()
    assert notes["note"].str.len().gt(0).all()


def main():
    raw = pd.read_csv(RAW)
    df, notes = clean(raw)
    validate(df, notes)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_DIR / "chocolate_clean.csv", index=False)
    notes.to_csv(OUT_DIR / "tasting_notes.csv", index=False)

    print(f"Raw:     {raw.shape[0]:,} rows x {raw.shape[1]} columns")
    print(f"Clean:   {df.shape[0]:,} rows x {df.shape[1]} columns")
    print(f"Notes:   {len(notes):,} (bar, note) pairs, "
          f"{notes['note'].nunique():,} distinct notes")
    print(f"Bean origins: {raw['country_of_bean_origin'].nunique()} raw labels -> "
          f"{df['bean_country'].nunique()} countries (+ Blend)")
    print(f"Maker locations: {raw['company_location'].nunique()} raw labels -> "
          f"{df['maker_country'].nunique()} countries")
    print(f"Same-country bars: {df['same_country'].sum():,}")
    print("Validation passed.")


if __name__ == "__main__":
    main()
