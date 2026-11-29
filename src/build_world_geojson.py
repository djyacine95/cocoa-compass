"""One-off helper: convert Natural Earth 1:110m country outlines to GeoJSON.

The outlines (public domain, https://www.naturalearthdata.com/) are the
`naturalearth_lowres` shapefile that shipped inside geopandas 0.14. The output,
data/geo/world_lowres.geojson, is committed so nobody needs to re-run this; it
is used by the static map (src/visualizations.py) and embedded in the
dashboard so the map works offline without Plotly's CDN.

Usage:
    pip install pyshp
    python src/build_world_geojson.py path/to/naturalearth_lowres.shp
"""
import json
import sys
from pathlib import Path

import shapefile  # pyshp

OUT = Path(__file__).resolve().parents[1] / "data" / "geo" / "world_lowres.geojson"


def rnd(obj, nd=2):
    if isinstance(obj, (list, tuple)):
        return [rnd(o, nd) for o in obj]
    return round(obj, nd)


def main(shp):
    reader = shapefile.Reader(shp)
    features = []
    for sr in reader.shapeRecords():
        rec = sr.record.as_dict()
        if rec["iso_a3"] in ("-99", "ATA"):   # Kosovo has no ISO code; drop Antarctica
            continue
        geom = sr.shape.__geo_interface__
        geom = {"type": geom["type"], "coordinates": rnd(geom["coordinates"])}
        features.append({"type": "Feature", "id": rec["iso_a3"],
                         "properties": {"name": rec["name"], "iso3": rec["iso_a3"]},
                         "geometry": geom})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"type": "FeatureCollection", "features": features}, separators=(",", ":")))
    print(f"wrote {OUT} ({len(features)} countries, {OUT.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    main(sys.argv[1])
