"""Optional ML extension: can bar features predict a "highly recommended" rating?

Target: is_high_rated (rating >= 3.5), 38.6% of bars.
Features: cocoa %, ingredient flags, number of ingredients, bean-growing region,
maker region, U.S. maker, same-country production, review year.
Tasting notes are deliberately NOT used: the reviewer writes them together with
the rating, so they would leak the answer.

Models: majority-class baseline, logistic regression, random forest.
Stratified 75/25 train/test split + 5-fold cross-validation on the training set,
random_state = 42 everywhere.

Writes results/model_results.md, results/model_metrics.json,
       figures/fig8_model_importance.png

Usage:
    python src/model.py
"""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
SEED = 42

NUMERIC = ["cocoa_pct", "cocoa_dist70", "n_ingredients", "review_date"]
BINARY = ["has_lecithin", "has_vanilla", "has_cocoa_butter", "has_other_sweetener", "has_salt",
          "same_country", "us_maker", "ingredients_known"]
CATEGORICAL = ["bean_region", "maker_region"]
READABLE = {
    "cocoa_pct": "Cocoa %", "cocoa_dist70": "Distance from 70% cocoa", "n_ingredients": "Number of ingredients",
    "review_date": "Review year", "has_lecithin": "Lecithin", "has_vanilla": "Vanilla",
    "has_cocoa_butter": "Added cocoa butter", "has_other_sweetener": "Non-sugar sweetener", "has_salt": "Salt",
    "same_country": "Made in bean's country", "us_maker": "U.S. maker", "ingredients_known": "Ingredient list known",
    "bean_region": "Bean-growing region", "maker_region": "Maker region",
}


def load():
    df = pd.read_csv(ROOT / "data" / "processed" / "chocolate_clean.csv")
    X = pd.DataFrame({
        "cocoa_pct": df["cocoa_pct"],
        "cocoa_dist70": (df["cocoa_pct"] - 70).abs(),
        # 87 bars without a list: use the median count, and flag them with ingredients_known
        "n_ingredients": df["n_ingredients"].fillna(df["n_ingredients"].median()),
        "review_date": df["review_date"],
        "bean_region": df["bean_region"],
        "maker_region": df["maker_region"],
        "us_maker": (df["maker_country"] == "United States").astype(int),
        "same_country": df["same_country"].astype(int),
        "ingredients_known": df["ingredients_known"].astype(int),
    })
    for col in ["has_lecithin", "has_vanilla", "has_cocoa_butter", "has_other_sweetener", "has_salt"]:
        X[col] = df[col].map({True: 1, False: 0, "True": 1, "False": 0}).fillna(0).astype(int)
    y = df["is_high_rated"].astype(int)
    return df, X[NUMERIC + BINARY + CATEGORICAL], y


def metrics(y_true, pred, proba):
    return {
        "accuracy": accuracy_score(y_true, pred),
        "balanced_accuracy": balanced_accuracy_score(y_true, pred),
        "precision": precision_score(y_true, pred, zero_division=0),
        "recall": recall_score(y_true, pred, zero_division=0),
        "f1": f1_score(y_true, pred, zero_division=0),
        "roc_auc": roc_auc_score(y_true, proba) if proba is not None else 0.5,
    }


def main():
    df, X, y = load()
    X_tr, X_te, y_tr, y_te, idx_tr, idx_te = train_test_split(
        X, y, X.index, test_size=0.25, stratify=y, random_state=SEED)

    prep = ColumnTransformer([
        ("num", StandardScaler(), NUMERIC),
        ("bin", "passthrough", BINARY),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
    ])
    models = {
        "Baseline (always 'not high')": DummyClassifier(strategy="most_frequent"),
        "Logistic regression": Pipeline([("prep", prep), ("clf", LogisticRegression(
            max_iter=2000, class_weight="balanced", random_state=SEED))]),
        "Random forest": Pipeline([("prep", prep), ("clf", RandomForestClassifier(
            n_estimators=400, min_samples_leaf=10, max_features="sqrt", class_weight="balanced",
            random_state=SEED, n_jobs=-1))]),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    results, cv_auc, fitted = {}, {}, {}
    for name, model in models.items():
        cv_auc[name] = cross_val_score(model, X_tr, y_tr, cv=cv, scoring="roc_auc")
        model.fit(X_tr, y_tr)
        fitted[name] = model
        proba = model.predict_proba(X_te)[:, 1]
        pred = model.predict(X_te)
        results[name] = metrics(y_te, pred, proba if name.startswith(("Logistic", "Random")) else None)
        results[name]["cv_auc_mean"] = cv_auc[name].mean()
        results[name]["cv_auc_sd"] = cv_auc[name].std()
        results[name]["confusion"] = confusion_matrix(y_te, pred).tolist()

    best_name = max(["Logistic regression", "Random forest"], key=lambda n: results[n]["cv_auc_mean"])
    best = fitted[best_name]

    # Subgroup check: does the best model work equally well for U.S. and non-U.S. makers?
    sub_rows = []
    proba = best.predict_proba(X_te)[:, 1]
    pred = best.predict(X_te)
    groups = {"U.S. makers": X_te["us_maker"] == 1, "Non-U.S. makers": X_te["us_maker"] == 0,
              "Same-country bars": X_te["same_country"] == 1,
              "Reviewed 2006–2012": X_te["review_date"] <= 2012, "Reviewed 2013–2021": X_te["review_date"] >= 2013}
    for g, mask in groups.items():
        m = metrics(y_te[mask], pred[mask], proba[mask])
        sub_rows.append({"Group": g, "n (test)": int(mask.sum()), "% high-rated": y_te[mask].mean() * 100,
                         "Accuracy": m["accuracy"], "Recall": m["recall"], "Precision": m["precision"],
                         "ROC AUC": m["roc_auc"], "Predicted high (%)": pred[mask].mean() * 100})
    sub = pd.DataFrame(sub_rows)

    # Permutation importance on the test set (model-agnostic, on original columns)
    imp = permutation_importance(best, X_te, y_te, scoring="roc_auc", n_repeats=30, random_state=SEED, n_jobs=-1)
    importance = (pd.DataFrame({"feature": X.columns, "mean": imp.importances_mean, "sd": imp.importances_std})
                  .sort_values("mean", ascending=False))
    importance["label"] = importance["feature"].map(READABLE)

    # ---------------- figure ----------------
    BLUE, INK2 = "#257de0", "#555555"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": "#bdbdbd"})
    top = importance.head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5.4))
    ax.barh(top["label"], top["mean"], xerr=top["sd"], color=BLUE, height=0.6, error_kw=dict(ecolor=INK2, lw=1))
    ax.axvline(0, color="#999999", lw=0.8)
    ax.grid(axis="x", color="#e3e3e3", lw=0.6)
    ax.set_axisbelow(True)
    ax.set_xlabel("Drop in test ROC AUC when the feature is shuffled (mean ± SD, 30 repeats)", color=INK2)
    r = results[best_name]
    ax.set_title(f"What the {best_name.lower()} relies on to predict a 3.5+ bar", loc="left",
                 fontweight="bold", fontsize=13.5, pad=26)
    top3 = ", ".join(importance["label"].head(3).str.lower())
    ax.text(0, 1.02, f"Test ROC AUC {r['roc_auc']:.2f} (0.5 = guessing, 1 = perfect). Top signals: {top3}. "
                     "All effects are small.", transform=ax.transAxes, fontsize=10, color=INK2)
    fig.text(0.01, -0.02, "Permutation importance on the held-out 25% test set (n = 633).",
             fontsize=8.5, color=INK2)
    fig.savefig(ROOT / "figures" / "fig8_model_importance.png", dpi=300, bbox_inches="tight")
    fig.savefig(ROOT / "figures" / "fig8_model_importance.pdf", bbox_inches="tight")
    plt.close(fig)

    # ---------------- write-up ----------------
    table = pd.DataFrame({n: {k: v for k, v in r.items() if k != "confusion"} for n, r in results.items()}).T
    table = table[["accuracy", "balanced_accuracy", "precision", "recall", "f1", "roc_auc", "cv_auc_mean", "cv_auc_sd"]]
    cm = results[best_name]["confusion"]
    base_acc = results["Baseline (always 'not high')"]["accuracy"]
    md = [
        "# ML Extension: Predicting a 'Highly Recommended' Bar", "",
        "Generated by `src/model.py`.", "",
        f"**Task:** classify whether a bar is rated ≥ 3.5 ({y.mean()*100:.1f}% of bars) from features known before "
        "tasting: cocoa %, ingredients, growing region, maker region, U.S. maker, same-country production and review year. "
        "Tasting notes are excluded because they are written together with the rating (target leakage).", "",
        f"**Setup:** stratified 75/25 split (train {len(X_tr):,}, test {len(X_te):,}), 5-fold stratified CV on the "
        f"training set, `random_state = {SEED}`. Both models use `class_weight='balanced'` so they do not simply "
        "predict the majority class.", "",
        "## Results on the held-out test set", "",
        table.round(3).to_markdown(), "",
        f"**Confusion matrix — {best_name}** (rows = actual, columns = predicted):", "",
        "| | Predicted not high | Predicted high |", "|---|---|---|",
        f"| **Actually not high** | {cm[0][0]} | {cm[0][1]} |",
        f"| **Actually high (≥ 3.5)** | {cm[1][0]} | {cm[1][1]} |", "",
        "## Feature importance (permutation, test set)", "",
        importance[["label", "mean", "sd"]].rename(columns={"label": "Feature", "mean": "AUC drop", "sd": "SD"})
        .round(4).to_markdown(index=False), "",
        "## Subgroup check", "",
        sub.round(3).to_markdown(index=False), "",
        "## Interpretation", "",
        f"- The baseline that always predicts 'not high' is {base_acc*100:.0f}% accurate but finds none of the good bars "
        "(recall 0), which is why accuracy alone is misleading here.",
        f"- The {best_name.lower()} reaches a test ROC AUC of {results[best_name]['roc_auc']:.2f} "
        f"(cross-validated {results[best_name]['cv_auc_mean']:.2f} ± {results[best_name]['cv_auc_sd']:.2f}) and "
        f"balanced accuracy {results[best_name]['balanced_accuracy']:.2f}: better than chance, but **weak**. "
        "This matches the regression (R² ≈ 0.07): the features in the dataset describe the recipe, not the "
        "craft that makes a bar great.",
        "- The most useful features are " + ", ".join(importance["label"].head(4).str.lower()) + ". "
        "Review year ranks high because older reviews (when vanilla-heavy, mass-market bars were common and the "
        "reviewer's scale may have been stricter) are rated lower. Growing region adds a little predictive signal "
        "once combined with the other features, but shuffling it lowers the AUC by only about "
        f"{importance.set_index('feature').loc['bean_region', 'mean']:.3f}, consistent with the ANOVA finding that "
        "origin averages barely differ.",
        "- **Subgroups:** compare recall and AUC across the rows above. Differences between U.S. and non-U.S. makers and "
        "between early and recent reviews partly reflect different base rates of high-rated bars, and the small "
        "same-country test group makes its numbers unstable. A model this weak should not be used to judge "
        "any individual maker.", "",
        "**Conclusion:** the model is a useful check on the statistics, not a practical tool. It confirms which "
        "measurable factors matter and how little they explain together.",
    ]
    (ROOT / "results" / "model_results.md").write_text("\n".join(md))
    out = {"best_model": best_name, "results": results, "subgroups": sub.to_dict(orient="records"),
           "importance": importance[["feature", "mean", "sd"]].to_dict(orient="records"),
           "n_train": len(X_tr), "n_test": len(X_te)}
    (ROOT / "results" / "model_metrics.json").write_text(json.dumps(out, indent=2, default=float))
    print(table.round(3).to_string())
    print(sub.round(3).to_string())
    print(importance[["label", "mean", "sd"]].round(4).to_string())


if __name__ == "__main__":
    main()
