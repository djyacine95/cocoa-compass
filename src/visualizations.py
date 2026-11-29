"""Static visualization story for Cocoa Compass (Milestone 2).

Reads  data/processed/chocolate_clean.csv, results/note_associations.csv,
       results/origin_summary.csv
Writes figures/fig1_rating_distribution.png ... fig6_tasting_notes.png
       (PNG at 300 dpi + PDF copies)

Story: the overall picture -> what predicts a good bar -> what a good bar tastes like.

Design system (applies to every figure):
  * Colorblind-safe palette, checked with a CVD validator:
      blue  #257de0 (main series / "without")   orange #f47230 (contrast / "with")
      gray  #9c9c9c (context, de-emphasised)    red #dc3c3d / blue for the diverging chart
  * Direct labels on the key marks, so color is never the only cue.
  * Hairline gray grid, no top/right spines, 11+ pt text.

Usage:
    python src/visualizations.py
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
RES = ROOT / "results"
FIG = ROOT / "figures"

BLUE, ORANGE, GRAY, RED = "#257de0", "#f47230", "#9c9c9c", "#dc3c3d"
INK, INK2, GRID = "#191919", "#555555", "#e3e3e3"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.labelsize": 11,
    "axes.labelcolor": INK2,
    "axes.edgecolor": "#bdbdbd",
    "axes.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "text.color": INK,
    "figure.dpi": 100,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "legend.frameon": False,
})


def subtitle(ax, text, y=1.02):
    ax.text(0, y, text, transform=ax.transAxes, fontsize=10.5, color=INK2, va="bottom")


def source_note(fig, text="Source: Flavors of Cacao via TidyTuesday (2022). n = 2,530 bars reviewed 2006–2021.", y=-0.02):
    fig.text(0.01, y, text, fontsize=8.5, color=INK2, ha="left", va="top")


def save(fig, name):
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / f"{name}.png")
    fig.savefig(FIG / f"{name}.pdf")
    plt.close(fig)
    print(f"  saved figures/{name}.png")


def mean_ci(x):
    x = np.asarray(x, float)
    m = x.mean()
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else np.nan
    return m, h


# --------------------------------------------------------------------------- #
def fig1_distribution(df):
    """Bar chart of the 12 discrete rating values (a histogram would split bins)."""
    counts = df["rating"].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(9, 5))
    colors = [ORANGE if r >= 3.5 else BLUE for r in counts.index]
    ax.bar(counts.index, counts.values, width=0.2, color=colors, zorder=3)
    for r, c in counts.items():
        ax.text(r, c + 8, f"{c}", ha="center", fontsize=9, color=INK2)
    ax.set_xticks(counts.index)
    ax.set_xticklabels([f"{v:g}" for v in counts.index])
    ax.set_xlabel("Expert rating (1 = unpleasant, 3 = recommended, 4 = outstanding)")
    ax.set_ylabel("Number of bars")
    ax.grid(axis="x", visible=False)
    ax.set_title("Most bars are 'recommended'; very few are bad", pad=28)
    subtitle(ax, f"Ratings use only 12 values and none exceed 4.0. Median {df['rating'].median():g}, "
                 f"mean {df['rating'].mean():.2f}.")
    hi = df["is_high_rated"].mean() * 100
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=BLUE, label=f"Below 3.5: {100-hi:.0f}% of bars"),
                       Patch(color=ORANGE, label=f"Highly recommended (≥ 3.5): {hi:.0f}% of bars")],
              loc="upper left", fontsize=10.5)
    ax.set_xlim(0.8, 4.2)
    source_note(fig)
    save(fig, "fig1_rating_distribution")


def fig2_cocoa(df):
    """Jittered scatter + binned means with CI + quadratic fit."""
    rng = np.random.default_rng(42)
    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    jx = df["cocoa_pct"] + rng.uniform(-0.6, 0.6, len(df))
    jy = df["rating"] + rng.uniform(-0.08, 0.08, len(df))
    ax.scatter(jx, jy, s=9, color=GRAY, alpha=0.35, linewidths=0, zorder=2, label="Individual bars (jittered)")

    bins = [40, 60, 65, 68, 70, 71, 72, 73, 75, 78, 80, 85, 90, 101]
    df = df.assign(bin=pd.cut(df["cocoa_pct"], bins, right=False))
    g = df.groupby("bin", observed=True).agg(x=("cocoa_pct", "mean"), n=("rating", "size"),
                                             m=("rating", "mean"), s=("rating", "std"))
    g = g[g["n"] >= 10]
    h = stats.t.ppf(0.975, g["n"] - 1) * g["s"] / np.sqrt(g["n"])
    ax.errorbar(g["x"], g["m"], yerr=h, fmt="o", color=BLUE, ms=7, lw=1.6, capsize=3, zorder=4,
                label="Mean rating per cocoa range (95% CI)")

    coef = np.polyfit(df["cocoa_pct"], df["rating"], 2)
    xs = np.linspace(50, 100, 200)
    ax.plot(xs, np.polyval(coef, xs), color=ORANGE, lw=2, zorder=3, label="Quadratic trend")
    peak = -coef[1] / (2 * coef[0])
    ax.axvline(peak, color=INK2, lw=0.8, zorder=1)
    ax.text(peak + 0.6, 1.25, f"Trend peaks at ~{peak:.0f}%", fontsize=10, color=INK)

    r, _ = stats.pearsonr(df["cocoa_pct"], df["rating"])
    ax.set_xlabel("Cocoa content (%)")
    ax.set_ylabel("Expert rating")
    ax.set_ylim(0.8, 4.3)
    ax.set_title("Ratings peak around 70% cocoa and fall for very dark bars", pad=28)
    subtitle(ax, f"Weak overall link (Pearson r = {r:.2f}), but bars at 85%+ score clearly lower. "
                 "Ranges with fewer than 10 bars omitted from the means.")
    ax.legend(loc="lower left", fontsize=9.5)
    source_note(fig)
    save(fig, "fig2_cocoa_vs_rating")


def fig3_origins(df):
    """Dot plot with 95% CI for the 21 origins with >= 30 reviews."""
    origin = pd.read_csv(RES / "origin_summary.csv", index_col=0).sort_values("mean")
    overall = df.loc[~df["is_blend"], "rating"].mean()
    fig, ax = plt.subplots(figsize=(9, 7.5))
    y = np.arange(len(origin))
    ax.hlines(y, origin["ci_low"], origin["ci_high"], color=BLUE, lw=2, alpha=0.55, zorder=2)
    ax.scatter(origin["mean"], y, color=BLUE, s=48, zorder=3, edgecolor="white", linewidth=1.5)
    ax.axvline(overall, color=ORANGE, lw=1.6, zorder=1)
    ax.text(overall, len(origin) - 0.2, f" Average of all\n single-origin bars ({overall:.2f})",
            fontsize=9.5, color=INK, va="bottom")
    ax.set_yticks(y)
    ax.set_yticklabels([f"{c}  (n={n})" for c, n in zip(origin.index, origin["n"])], fontsize=9.5)
    ax.set_xlabel("Mean expert rating with 95% confidence interval")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(2.9, 3.5)
    ax.set_ylim(-0.7, len(origin) + 1.2)
    ax.set_title("Where the beans grew barely changes the rating", pad=28)
    subtitle(ax, "21 origins with ≥ 30 reviews. Every interval overlaps the overall average; "
                 "ANOVA p = 0.62, Kruskal-Wallis p = 0.87.")
    source_note(fig, "Source: Flavors of Cacao via TidyTuesday (2022). Blends excluded. Note: the x-axis starts at "
                     "2.9 to show the intervals; all differences between origins are < 0.16 points.")
    save(fig, "fig3_origin_ratings")


def fig4_ingredients(df):
    """Dumbbell: mean rating with vs without each ingredient (known lists only)."""
    k = df[df["ingredients_known"]]
    items = [("has_vanilla", "Vanilla"), ("has_other_sweetener", "Non-sugar sweetener"),
             ("has_lecithin", "Lecithin (emulsifier)"), ("has_salt", "Salt"),
             ("has_cocoa_butter", "Added cocoa butter")]
    rows = []
    for col, label in items:
        w = k.loc[k[col] == True, "rating"]   # noqa: E712
        wo = k.loc[k[col] == False, "rating"]  # noqa: E712
        (mw, hw), (mo, ho) = mean_ci(w), mean_ci(wo)
        p = stats.ttest_ind(w, wo, equal_var=False).pvalue
        rows.append(dict(label=label, n_w=len(w), mw=mw, hw=hw, mo=mo, ho=ho, p=p))
    t = pd.DataFrame(rows).iloc[::-1].reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    y = np.arange(len(t))
    ax.hlines(y, t["mw"], t["mo"], color="#cfcfcf", lw=3, zorder=1)
    ax.errorbar(t["mo"], y + 0.12, xerr=t["ho"], fmt="o", color=BLUE, ms=8, capsize=2, lw=1.2,
                zorder=3, label="Without the ingredient")
    ax.errorbar(t["mw"], y - 0.12, xerr=t["hw"], fmt="D", color=ORANGE, ms=7, capsize=2, lw=1.2,
                zorder=3, label="With the ingredient")
    for i, r in t.iterrows():
        diff = r["mw"] - r["mo"]
        star = "p < 0.05" if r["p"] < 0.05 else "n.s."
        ax.text(3.40, i, f"{diff:+.2f}  {star}", va="center", fontsize=9, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{l}\n(n with = {n})" for l, n in zip(t["label"], t["n_w"])], fontsize=10)
    ax.set_xlim(2.75, 3.6)
    ax.set_xlabel("Mean expert rating (95% CI)")
    ax.grid(axis="y", visible=False)
    ax.text(3.40, len(t) - 0.45, "With − without", fontsize=9.5, color=INK2, fontweight="bold")
    ax.set_ylim(-0.6, len(t) - 0.25)
    ax.set_title("Simpler recipes score higher: vanilla is the biggest penalty", pad=28)
    subtitle(ax, "Bars with known ingredient lists (n = 2,443). Welch t-test, unadjusted p; n.s. = not significant.")
    ax.legend(loc="upper left", fontsize=9.5, ncol=2, bbox_to_anchor=(0, -0.11))
    source_note(fig, y=-0.08)
    save(fig, "fig4_ingredients")


def fig5_time(df):
    """Three small multiples sharing the year axis (no dual axis)."""
    yr = df.groupby("review_date").agg(n=("rating", "size"), m=("rating", "mean"), s=("rating", "std"))
    yr["h"] = stats.t.ppf(0.975, yr["n"] - 1) * yr["s"] / np.sqrt(yr["n"])
    k = df[df["ingredients_known"]].copy()
    k["has_vanilla"] = k["has_vanilla"].astype(bool)
    van = k.groupby("review_date")["has_vanilla"].mean() * 100

    fig, axes = plt.subplots(3, 1, figsize=(9.5, 8.5), sharex=True,
                             gridspec_kw=dict(height_ratios=[2.2, 1.4, 1.1], hspace=0.38))
    ax = axes[0]
    ax.fill_between(yr.index, yr["m"] - yr["h"], yr["m"] + yr["h"], color=BLUE, alpha=0.15, lw=0)
    ax.plot(yr.index, yr["m"], color=BLUE, lw=2, marker="o", ms=5)
    ax.set_ylabel("Mean rating")
    ax.set_ylim(2.8, 3.55)
    ax.text(2006, 2.83, "Shaded band = 95% CI", fontsize=9, color=INK2)
    ax.annotate(f"{yr['m'].iloc[0]:.2f}", (2006, yr["m"].iloc[0]), xytext=(-6, -16),
                textcoords="offset points", fontsize=9.5, ha="right")
    ax.annotate(f"{yr['m'].iloc[-1]:.2f}", (2021, yr["m"].iloc[-1]), xytext=(4, 6),
                textcoords="offset points", fontsize=9.5)
    ax.set_title("Ratings rose as makers dropped vanilla", pad=30)
    subtitle(ax, "Mean rating by review year (top), share of bars containing vanilla (middle), "
                 "and number of reviews (bottom).", y=1.03)

    ax = axes[1]
    ax.plot(van.index, van.values, color=ORANGE, lw=2, marker="D", ms=4.5)
    ax.set_ylabel("% with vanilla")
    ax.set_ylim(0, 85)
    ax.annotate(f"{van.iloc[0]:.0f}%", (2006, van.iloc[0]), xytext=(6, 0), textcoords="offset points",
                fontsize=9.5, va="center")
    ax.annotate(f"{van.iloc[-1]:.0f}%", (2021, van.iloc[-1]), xytext=(4, 8), textcoords="offset points",
                fontsize=9.5)

    ax = axes[2]
    ax.bar(yr.index, yr["n"], color=GRAY, width=0.6, zorder=3)
    ax.set_ylabel("Reviews")
    ax.grid(axis="x", visible=False)
    for y_, n in yr["n"].items():
        if n < 90:
            ax.text(y_, n + 8, str(n), ha="center", fontsize=8.5, color=INK2)
    ax.set_ylim(0, 330)
    ax.set_xticks(range(2006, 2022))
    ax.set_xticklabels([str(y)[2:] if y not in (2006, 2021) else str(y) for y in range(2006, 2022)])
    ax.set_xlabel("Review year (labels: years with < 90 reviews are less reliable)")
    source_note(fig)
    save(fig, "fig5_ratings_over_time")


def fig6_notes():
    """Diverging bar of odds ratios (log scale) for the strongest tasting notes."""
    na = pd.read_csv(RES / "note_associations.csv", index_col=0)
    sig = na[na["p_fdr"] < 0.05].copy()
    # avoid log(0): notes never in a high-rated bar get a Haldane-corrected odds ratio
    hi_total, lo_total = 977, 2530 - 977
    sig["or_adj"] = ((sig["n_high"] + 0.5) / (hi_total - sig["n_high"] + 0.5)) / \
                    ((sig["n_low"] + 0.5) / (lo_total - sig["n_low"] + 0.5))
    pos = sig[sig["or_adj"] > 1].nlargest(8, "or_adj")
    neg = sig[sig["or_adj"] < 1].nsmallest(8, "or_adj")
    t = pd.concat([neg.iloc[::-1], pos.iloc[::-1]]).sort_values("or_adj")
    t["log2"] = np.log2(t["or_adj"])

    fig, ax = plt.subplots(figsize=(9.5, 7))
    y = np.arange(len(t))
    colors = [BLUE if v > 0 else RED for v in t["log2"]]
    ax.barh(y, t["log2"], color=colors, height=0.62, zorder=3)
    for i, (note, r) in enumerate(t.iterrows()):
        x = r["log2"]
        ax.text(x + (0.12 if x > 0 else -0.12), i, f"{note}  ({r['pct_high']:.0f}% high-rated, n={int(r['n'])})",
                va="center", ha="left" if x > 0 else "right", fontsize=9.5)
    ax.axvline(0, color=INK2, lw=0.9, zorder=4)
    ax.set_yticks([])
    ticks = [-6, -4, -2, 0, 2]
    ax.set_xticks(ticks)
    ax.set_xticklabels(["1/64×", "1/16×", "1/4×", "same", "4×"])
    ax.set_xlim(-9.8, 5.6)
    ax.set_xlabel("Odds of a bar being highly rated (≥ 3.5) when the note is used, vs when it is not (log scale)")
    ax.grid(axis="y", visible=False)
    ax.text(0.15, len(t) - 0.4, "Goes with HIGH ratings →", color=BLUE, fontsize=10, fontweight="bold")
    ax.text(-0.15, -0.9, "← Goes with LOW ratings", color=RED, fontsize=10, fontweight="bold", ha="right")
    ax.set_ylim(-1.4, len(t))
    ax.set_title("What a great bar tastes like, in the reviewer's words", pad=28)
    subtitle(ax, "Strongest tasting notes (used ≥ 25 times; Fisher's exact test, FDR-adjusted p < 0.05). "
                 "Overall, 39% of bars are high-rated.")
    source_note(fig, "Source: Flavors of Cacao via TidyTuesday (2022). Odds ratios use a +0.5 correction "
                     "so notes never seen in a high-rated bar can be shown.")
    save(fig, "fig6_tasting_notes")


def fig7_map(df):
    """Bonus: choropleth of mean rating by bean origin (matplotlib + Natural Earth outlines)."""
    import json
    from matplotlib.patches import Polygon
    from matplotlib.collections import PatchCollection
    from matplotlib.colors import LinearSegmentedColormap, Normalize
    from geo import SMALL_COUNTRY_POINTS

    world = json.loads((ROOT / "data" / "geo" / "world_lowres.geojson").read_text())
    g = (df[~df["is_blend"]].groupby(["bean_country", "bean_iso3"])["rating"]
         .agg(n="size", mean="mean").reset_index())
    g = g[g["n"] >= 5].set_index("bean_iso3")
    cmap = LinearSegmentedColormap.from_list("blue", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
    norm = Normalize(3.0, 3.35)

    fig, ax = plt.subplots(figsize=(12, 5.6))
    patches, colors = [], []
    for f in world["features"]:
        polys = f["geometry"]["coordinates"]
        if f["geometry"]["type"] == "Polygon":
            polys = [polys]
        iso = f["id"]
        # U.S.-grown cacao is Hawaiian: color a Hawaii dot instead of the whole country
        color = cmap(norm(g.loc[iso, "mean"])) if iso in g.index and iso != "USA" else "#ececec"
        for poly in polys:
            patches.append(Polygon(np.array(poly[0]), closed=True))
            colors.append(color)
    ax.add_collection(PatchCollection(patches, facecolor=colors, edgecolor="white", linewidth=0.4))
    points = dict(SMALL_COUNTRY_POINTS, USA=(20.8, -156.3))
    for iso, (lat, lon) in points.items():
        if iso in g.index:
            ax.scatter(lon, lat, s=45, color=cmap(norm(g.loc[iso, "mean"])), edgecolor=INK, linewidth=0.6,
                       zorder=5)
    label_at = {"VEN": (-62, 30), "DOM": (-40, 18), "ECU": (-105, 5), "PER": (-100, -18),
                "MDG": (68, -28), "VNM": (135, 25), "USA": (-156, 31)}
    for iso, (tx, ty) in label_at.items():
        row = g.loc[iso]
        if iso in points:
            cy, cx = points[iso]
        else:
            f = next(f for f in world["features"] if f["id"] == iso)
            rings = ([f["geometry"]["coordinates"][0]] if f["geometry"]["type"] == "Polygon"
                     else [p[0] for p in f["geometry"]["coordinates"]])
            cx, cy = np.array(max(rings, key=len)).mean(axis=0)
        name = "Hawaii (U.S.)" if iso == "USA" else row["bean_country"]
        ax.annotate(f"{name}\n{row['mean']:.2f} (n={row['n']})", (cx, cy), xytext=(tx, ty), fontsize=8.5,
                    color=INK, ha="center", va="center",
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6, shrinkA=8))
    ax.axhspan(-20, 20, color=ORANGE, alpha=0.04, zorder=0)
    ax.text(-178, 21, "20°N", fontsize=8, color=INK2)
    ax.text(-178, -24, "20°S", fontsize=8, color=INK2)
    ax.set_xlim(-180, 180)
    ax.set_ylim(-38, 38)
    ax.set_xlim(-180, 160)
    ax.set_aspect("equal")
    ax.axis("off")
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    cb = fig.colorbar(sm, ax=ax, orientation="horizontal", fraction=0.04, pad=0.02, shrink=0.35, anchor=(0.0, 1))
    cb.set_label("Mean rating (gray = fewer than 5 bars or not a cacao origin)", fontsize=9, color=INK2)
    cb.outline.set_visible(False)
    ax.set_title("Cacao comes from a narrow belt around the equator, and quality is spread across it", pad=26)
    subtitle(ax, "Mean rating by bean origin, origins with ≥ 5 bars. Dots mark small island nations. "
                 "Color range is narrow (3.0–3.35) on purpose: differences are small.", y=1.0)
    source_note(fig, "Source: Flavors of Cacao via TidyTuesday (2022); country outlines: Natural Earth 1:110m "
                     "(public domain). Blends excluded.")
    save(fig, "fig7_origin_map")


def main():
    df = pd.read_csv(DATA / "chocolate_clean.csv")
    print("Building figures...")
    fig1_distribution(df)
    fig2_cocoa(df)
    fig3_origins(df)
    fig4_ingredients(df)
    fig5_time(df)
    fig6_notes()
    fig7_map(df)


if __name__ == "__main__":
    main()
