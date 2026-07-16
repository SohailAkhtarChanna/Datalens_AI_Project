import google.generativeai as genai
import json


class GeminiNarrator:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-1.5-flash")

    def narrate(self, df, analysis) -> str:
        """Send a compact summary to Gemini and get a narrative back."""

        # Build a structured context for Gemini
        context = {
            "rows": analysis.shape[0],
            "columns": analysis.shape[1],
            "numeric_columns": analysis.numeric_cols,
            "categorical_columns": analysis.categorical_cols,
            "missing_values": analysis.missing_summary,
            "outliers_detected": analysis.outlier_summary,
            "duplicate_rows": analysis.duplicate_rows,
            "descriptive_stats": analysis.descriptive_stats,
            "skewness": analysis.skewness,
            "top_correlations": self._top_correlations(analysis),
            "value_counts_sample": {
                col: vals.to_dict()
                for col, vals in list(analysis.value_counts.items())[:3]
            },
        }

        prompt = f"""You are a senior data scientist writing an executive data story.

Here is the dataset summary in JSON:
{json.dumps(context, indent=2, default=str)}

Write a clear, insightful narrative (4–6 paragraphs) that:
1. Describes what this dataset appears to represent
2. Highlights the most interesting statistical patterns
3. Calls out data quality issues (missing values, outliers, duplicates) and their potential impact
4. Points out the strongest relationships between variables
5. Ends with 2-3 concrete analytical recommendations

Use plain English. Be specific with numbers. Do not use bullet points — write in flowing paragraphs.
Do not use markdown headers. Keep the tone professional but accessible."""

        response = self.model.generate_content(prompt)
        return response.text

    def _top_correlations(self, analysis) -> list:
        """Extract top 5 strongest correlations as a list of dicts."""
        if analysis.correlations is None:
            return []
        corr = analysis.correlations.abs()
        pairs = []
        cols = corr.columns.tolist()
        for i in range(len(cols)):
            for j in range(i + 1, len(cols)):
                pairs.append({
                    "col_a": cols[i],
                    "col_b": cols[j],
                    "correlation": round(float(corr.iloc[i, j]), 3),
                })
        return sorted(pairs, key=lambda x: -x["correlation"])[:5]
