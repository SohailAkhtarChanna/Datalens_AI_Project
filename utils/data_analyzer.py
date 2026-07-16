import pandas as pd
import numpy as np
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AnalysisResult:
    shape: tuple
    numeric_cols: list
    categorical_cols: list
    datetime_cols: list
    missing_summary: dict        # col -> {count, pct}
    outlier_summary: dict        # col -> {count, pct}
    descriptive_stats: dict      # col -> dict of stats
    correlations: Any            # pd.DataFrame or None
    value_counts: dict           # cat col -> Series (top 10)
    skewness: dict               # numeric col -> float
    duplicate_rows: int
    memory_mb: float
    column_types: dict           # col -> inferred type label


class DataAnalyzer:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self._infer_types()

    def _infer_types(self):
        """Try to parse object columns as datetime."""
        for col in self.df.select_dtypes(include="object").columns:
            try:
                parsed = pd.to_datetime(self.df[col], infer_format=True)
                if parsed.notna().sum() / len(self.df) > 0.7:
                    self.df[col] = parsed
            except Exception:
                pass

    def run(self) -> AnalysisResult:
        df = self.df

        numeric_cols   = df.select_dtypes(include=[np.number]).columns.tolist()
        cat_cols       = df.select_dtypes(include=["object", "category"]).columns.tolist()
        datetime_cols  = df.select_dtypes(include=["datetime64"]).columns.tolist()

        # Missing values
        missing_summary = {}
        for col in df.columns:
            count = int(df[col].isna().sum())
            pct   = round(count / len(df) * 100, 1)
            if count > 0:
                missing_summary[col] = {"count": count, "pct": pct}

        # Outliers (IQR method)
        outlier_summary = {}
        for col in numeric_cols:
            q1, q3 = df[col].quantile(0.25), df[col].quantile(0.75)
            iqr = q3 - q1
            mask = (df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)
            count = int(mask.sum())
            if count > 0:
                outlier_summary[col] = {"count": count, "pct": round(count / len(df) * 100, 1)}

        # Descriptive stats
        descriptive_stats = {}
        for col in numeric_cols:
            s = df[col].dropna()
            descriptive_stats[col] = {
                "mean":   round(float(s.mean()), 4),
                "median": round(float(s.median()), 4),
                "std":    round(float(s.std()), 4),
                "min":    round(float(s.min()), 4),
                "max":    round(float(s.max()), 4),
                "q25":    round(float(s.quantile(0.25)), 4),
                "q75":    round(float(s.quantile(0.75)), 4),
            }

        # Correlations
        correlations = None
        if len(numeric_cols) >= 2:
            correlations = df[numeric_cols].corr()

        # Value counts for categoricals
        value_counts = {}
        for col in cat_cols:
            value_counts[col] = df[col].value_counts().head(10)

        # Skewness
        skewness = {}
        for col in numeric_cols:
            skewness[col] = round(float(df[col].skew()), 3)

        # Column type labels
        column_types = {}
        for col in df.columns:
            if col in numeric_cols:
                column_types[col] = "Numeric"
            elif col in datetime_cols:
                column_types[col] = "Datetime"
            elif col in cat_cols:
                if df[col].nunique() <= 20:
                    column_types[col] = "Categorical"
                else:
                    column_types[col] = "High-cardinality text"
            else:
                column_types[col] = "Other"

        return AnalysisResult(
            shape           = df.shape,
            numeric_cols    = numeric_cols,
            categorical_cols= cat_cols,
            datetime_cols   = datetime_cols,
            missing_summary = missing_summary,
            outlier_summary = outlier_summary,
            descriptive_stats = descriptive_stats,
            correlations    = correlations,
            value_counts    = value_counts,
            skewness        = skewness,
            duplicate_rows  = int(df.duplicated().sum()),
            memory_mb       = round(df.memory_usage(deep=True).sum() / 1024**2, 2),
            column_types    = column_types,
        )
