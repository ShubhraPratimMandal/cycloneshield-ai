"""Reproducible CIC-IDS2017 classifier benchmark.

This script intentionally does not invent results. It reads local CSV files,
creates a stratified holdout split, fits preprocessing only on training data,
and writes metrics generated from the observed data.
"""
from __future__ import annotations

import argparse
import json
import platform
import re
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix,
    f1_score, precision_score, recall_score
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier


LABEL_CANDIDATES = {"label", " Label", " Label "}
DROP_NAMES = {"flow id", "source ip", "destination ip", "timestamp", " Source IP", " Destination IP", " Timestamp"}


def normalize_column(name: object) -> str:
    return re.sub(r"\s+", " ", str(name)).strip()


def load_csvs(data_dir: Path) -> pd.DataFrame:
    files = sorted(data_dir.glob("*.csv"))
    if not files:
        raise FileNotFoundError(
            f"No CSV files found in {data_dir}. Download CIC-IDS2017 CSV files "
            "from the official Canadian Institute for Cybersecurity source."
        )
    frames = []
    for path in files:
        frame = pd.read_csv(path, low_memory=False)
        frame.columns = [normalize_column(c) for c in frame.columns]
        frames.append(frame)
        print(f"Loaded {path.name}: {len(frame):,} rows")
    combined = pd.concat(frames, ignore_index=True)
    combined = combined.loc[:, ~combined.columns.duplicated()]
    return combined


def prepare_data(frame: pd.DataFrame):
    label_col = next((c for c in frame.columns if c.lower() == "label"), None)
    if label_col is None:
        raise ValueError(f"Could not find a Label column. Found: {list(frame.columns)}")

    frame = frame.replace([np.inf, -np.inf], np.nan)
    frame[label_col] = frame[label_col].astype(str).str.strip()
    frame = frame.dropna(subset=[label_col])
    frame = frame[frame[label_col] != ""]
    y = frame.pop(label_col)

    drop_cols = [c for c in frame.columns if c.lower() in {x.lower() for x in DROP_NAMES}]
    if drop_cols:
        frame = frame.drop(columns=drop_cols)

    # Convert numeric-looking object columns where possible.
    for col in frame.select_dtypes(include=["object"]).columns:
        converted = pd.to_numeric(frame[col], errors="coerce")
        if converted.notna().mean() >= 0.95:
            frame[col] = converted

    # Drop columns entirely empty and constant columns.
    frame = frame.dropna(axis=1, how="all")
    constant = [c for c in frame.columns if frame[c].nunique(dropna=True) <= 1]
    if constant:
        frame = frame.drop(columns=constant)

    if frame.empty:
        raise ValueError("No usable feature columns remain after cleaning.")
    return frame, y


def build_models(numeric_cols, categorical_cols):
    numeric = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])
    categorical = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore"))
    ])
    prep = ColumnTransformer([
        ("num", numeric, numeric_cols),
        ("cat", categorical, categorical_cols)
    ], remainder="drop")

    models = {
        "DecisionTree": DecisionTreeClassifier(
            random_state=42, class_weight="balanced", min_samples_leaf=2
        ),
        "RandomForest": RandomForestClassifier(
            n_estimators=250, random_state=42, n_jobs=-1,
            class_weight="balanced_subsample", min_samples_leaf=1
        ),
        "LogisticRegression": LogisticRegression(
            max_iter=1000, class_weight="balanced", solver="lbfgs"
        ),
        "HistGradientBoosting": HistGradientBoostingClassifier(
            max_iter=150, learning_rate=0.1, random_state=42
        ),
    }
    return {name: Pipeline([("preprocess", prep), ("classifier", model)])
            for name, model in models.items()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"))
    parser.add_argument("--test-size", type=float, default=0.2)
    args = parser.parse_args()

    if not 0.1 <= args.test_size <= 0.4:
        raise ValueError("--test-size must be between 0.1 and 0.4")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    data = load_csvs(args.data_dir)
    X, y = prepare_data(data)

    # Remove classes too small to support stratified splitting.
    counts = y.value_counts()
    keep = counts[counts >= 2].index
    mask = y.isin(keep)
    X, y = X.loc[mask], y.loc[mask]
    if y.nunique() < 2:
        raise ValueError("At least two label classes with two or more samples are required.")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=args.test_size, random_state=42, stratify=y
    )

    numeric_cols = X_train.select_dtypes(include=["number", "bool"]).columns.tolist()
    categorical_cols = [c for c in X_train.columns if c not in numeric_cols]
    models = build_models(numeric_cols, categorical_cols)

    summary = []
    detail = {}
    for name, model in models.items():
        print(f"Training {name}...")
        model.fit(X_train, y_train)
        prediction = model.predict(X_test)
        report = classification_report(
            y_test, prediction, output_dict=True, zero_division=0
        )
        summary.append({
            "model": name,
            "accuracy": float(accuracy_score(y_test, prediction)),
            "macro_precision": float(precision_score(y_test, prediction, average="macro", zero_division=0)),
            "macro_recall": float(recall_score(y_test, prediction, average="macro", zero_division=0)),
            "macro_f1": float(f1_score(y_test, prediction, average="macro", zero_division=0)),
            "weighted_f1": float(f1_score(y_test, prediction, average="weighted", zero_division=0)),
        })
        detail[name] = {
            "classification_report": report,
            "confusion_matrix": confusion_matrix(y_test, prediction, labels=sorted(y.unique())).tolist(),
            "class_labels": sorted(y.unique().tolist()),
        }

    run = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "random_seed": 42,
        "test_size": args.test_size,
        "rows_after_cleaning": int(len(X)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "features": X.columns.tolist(),
        "label_distribution": {str(k): int(v) for k, v in y.value_counts().items()},
        "python_version": platform.python_version(),
        "pandas_version": pd.__version__,
        "scikit_learn_version": sklearn.__version__,
        "input_files": [p.name for p in sorted(args.data_dir.glob("*.csv"))],
        "models": summary,
        "details": detail,
        "limitations": [
            "Single stratified holdout split; repeated cross-validation is not yet implemented.",
            "Random row split may allow related flows to appear in both partitions.",
            "Results are dataset- and preprocessing-dependent and do not establish real-world operational effectiveness.",
            "Further leakage audits and external validation are required."
        ]
    }
    (args.output_dir / "metrics.json").write_text(json.dumps(run, indent=2), encoding="utf-8")
    pd.DataFrame(summary).to_csv(args.output_dir / "model_comparison.csv", index=False)
    print("\nExperiment complete. Results saved to", args.output_dir)
    print(pd.DataFrame(summary).to_string(index=False))


if __name__ == "__main__":
    main()
