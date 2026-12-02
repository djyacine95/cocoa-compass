"""Build the self-contained interactive dashboard (Milestone 3).

Reads  data/processed/chocolate_clean.csv, data/geo/world_lowres.geojson,
       dashboard/template.html
Writes dashboard/interactive_dashboard.html

The output embeds plotly.js (from the installed `plotly` Python package), the
cleaned data in a compact column format, and the country outlines, so the file
works offline: just double-click it. All filtering happens in the browser.

Usage:
    python src/build_dashboard.py
"""
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd
import plotly

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geo import SMALL_COUNTRY_POINTS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DASH = ROOT / "dashboard"


def codes(series):
    """Turn a text column into (lookup list, integer codes)."""
    cats = sorted(series.dropna().unique())
    index = {c: i for i, c in enumerate(cats)}
    return cats, [index[v] if isinstance(v, str) else -1 for v in series]


def nullable(series):
    return [None if pd.isna(v) else int(v) for v in series]


def main():
    df = pd.read_csv(ROOT / "data" / "processed" / "chocolate_clean.csv")
    makers, maker_codes = codes(df["company_manufacturer"])
    maker_countries, maker_country_codes = codes(df["maker_country"])
    origins, origin_codes = codes(df["bean_country"])
    origin_iso = [df.loc[df["bean_country"] == o, "bean_iso3"].iloc[0] for o in origins]
    bean_regions, bean_region_codes = codes(df["bean_region"])

    rng = np.random.default_rng(42)  # fixed jitter, so dots do not move when filtering
    data = {
        "makers": makers, "makerCountries": maker_countries, "origins": origins,
        "originIso": origin_iso, "beanRegions": bean_regions,
        "columns": {
            "maker": maker_codes, "makerCountry": maker_country_codes, "origin": origin_codes,
            "beanRegion": bean_region_codes,
            "bar": df["specific_bean_origin_or_bar_name"].tolist(),
            "cocoa": [float(x) if x % 1 else int(x) for x in df["cocoa_pct"]],
            "rating": df["rating"].tolist(),
            "year": df["review_date"].tolist(),
            "nIng": nullable(df["n_ingredients"]),
            "L": nullable(df["has_lecithin"].map({True: 1, False: 0, "True": 1, "False": 0})),
            "V": nullable(df["has_vanilla"].map({True: 1, False: 0, "True": 1, "False": 0})),
            "CB": nullable(df["has_cocoa_butter"].map({True: 1, False: 0, "True": 1, "False": 0})),
            "notes": df["notes_clean"].fillna("").tolist(),
            "jx": np.round(rng.uniform(-0.6, 0.6, len(df)), 2).tolist(),
            "jy": np.round(rng.uniform(-0.07, 0.07, len(df)), 3).tolist(),
        },
    }
    geo = (ROOT / "data" / "geo" / "world_lowres.geojson").read_text()
    points = {k: list(v) for k, v in SMALL_COUNTRY_POINTS.items()}
    plotly_js = (Path(plotly.__file__).parent / "package_data" / "plotly.min.js").read_text()

    def safe(text):  # never let embedded text close the <script> tag early
        return text.replace("</", "<\\/")

    html = (DASH / "template.html").read_text()
    html = html.replace("__DATA__", safe(json.dumps(data, separators=(",", ":"), ensure_ascii=False)))
    html = html.replace("__GEO__", safe(geo))
    html = html.replace("__POINTS__", json.dumps(points))
    html = html.replace("<script>__PLOTLY__</script>", "<script>" + safe(plotly_js) + "</script>")
    out = DASH / "interactive_dashboard.html"
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size/1e6:.1f} MB, plotly.js {plotly.__version__})")


if __name__ == "__main__":
    main()
