"""
Analytics engine — outlier detection, trend analysis, and structured
natural-language Q&A that returns Key Finding / Supporting Metrics /
Business Insight triples.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple


# ── Public type alias ─────────────────────────────────────────────────────────
StructuredAnswer = Dict[str, str]   # keys: finding, metrics, insight, color


# ── Outlier detection ─────────────────────────────────────────────────────────

def detect_outliers_iqr(series: pd.Series) -> Dict[str, Any]:
    """Return IQR-based outlier statistics for a numeric series."""
    q1, q3 = series.quantile(0.25), series.quantile(0.75)
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    outliers = series[(series < lower) | (series > upper)]
    return {
        "count":       len(outliers),
        "pct":         round(len(outliers) / len(series) * 100, 2) if len(series) else 0,
        "lower_bound": round(float(lower), 4),
        "upper_bound": round(float(upper), 4),
        "min_outlier": round(float(outliers.min()), 4) if len(outliers) else None,
        "max_outlier": round(float(outliers.max()), 4) if len(outliers) else None,
    }


def get_outlier_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Compute IQR outlier summary for all numeric columns."""
    rows = []
    for col in df.select_dtypes(include=[np.number]).columns:
        info = detect_outliers_iqr(df[col].dropna())
        rows.append({
            "Column":        col,
            "Outlier Count": info["count"],
            "Outlier %":     f"{info['pct']}%",
            "Lower Bound":   info["lower_bound"],
            "Upper Bound":   info["upper_bound"],
        })
    return pd.DataFrame(rows)


# ── Top-N grouping ────────────────────────────────────────────────────────────

def top_n_by_column(
    df: pd.DataFrame,
    group_col: str,
    value_col: str,
    n: int = 5,
    agg: str = "sum",
) -> pd.DataFrame:
    """Group by group_col, aggregate value_col, return top-N rows."""
    grouped = df.groupby(group_col)[value_col].agg(agg).reset_index()
    grouped.columns = [group_col, f"{agg}_{value_col}"]
    return grouped.nlargest(n, f"{agg}_{value_col}").reset_index(drop=True)


# ── Date column inference ─────────────────────────────────────────────────────

def infer_date_column(df: pd.DataFrame) -> Optional[str]:
    """Return the name of the first date-like column found, or None."""
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            return col
        if df[col].dtype == object:
            try:
                parsed = pd.to_datetime(df[col].dropna().head(20), errors="coerce")
                if parsed.notna().sum() > 12:
                    return col
            except Exception:
                pass
    return None


# ── Period-over-period growth ─────────────────────────────────────────────────

def compute_period_growth(
    df: pd.DataFrame,
    date_col: str,
    value_col: str,
) -> Tuple[float, str]:
    """
    Split the dataset into two halves by date and return the growth rate
    of value_col from the first half to the second half.

    Returns (growth_pct, direction) where direction is 'up', 'down', or 'flat'.
    """
    temp = df.copy()
    temp[date_col] = pd.to_datetime(temp[date_col], errors="coerce")
    temp = temp.dropna(subset=[date_col]).sort_values(date_col)
    if len(temp) < 4:
        return 0.0, "flat"
    mid = len(temp) // 2
    first_half  = temp.iloc[:mid][value_col].sum()
    second_half = temp.iloc[mid:][value_col].sum()
    if first_half == 0:
        return 0.0, "flat"
    growth = (second_half - first_half) / abs(first_half) * 100
    direction = "up" if growth > 1 else "down" if growth < -1 else "flat"
    return round(growth, 1), direction


# ── Structured Q&A engine ─────────────────────────────────────────────────────

def answer_question(question: str, df: pd.DataFrame) -> StructuredAnswer:
    """
    Parse a natural-language question and return a structured answer dict
    with keys: finding, metrics, insight, color.
    """
    if df.empty:
        return _answer("No data available", "Please upload a dataset first.", "", "blue")

    q = question.lower().strip()
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    sales_col  = _guess(num_cols, ["sales", "revenue", "amount"]) or (num_cols[0] if num_cols else None)
    profit_col = _guess(num_cols, ["profit", "margin", "earnings"])
    units_col  = _guess(num_cols, ["units", "quantity", "qty"])
    rating_col = _guess(num_cols, ["rating", "score"])
    prod_col   = _guess(cat_cols, ["product", "item", "name", "sku"])
    cat_col    = _guess(cat_cols, ["category", "segment", "type", "department"])
    region_col = _guess(cat_cols, ["region", "area", "zone", "territory", "state"])
    date_col   = infer_date_column(df)

    # ── highest / best product ────────────────────────────────────────────────
    if any(k in q for k in ["highest sales", "best product", "top product",
                             "highest revenue", "most revenue", "which product"]):
        if prod_col and sales_col:
            grp   = df.groupby(prod_col)[sales_col].sum()
            best  = grp.idxmax();  best_val = grp.max()
            worst = grp.idxmin();  worst_val = grp.min()
            total = grp.sum()
            share = best_val / total * 100 if total else 0
            top5  = grp.nlargest(5)
            metrics = "\n".join(f"• {p}: ${v:,.0f}" for p, v in top5.items())
            insight = (
                f"**{best}** accounts for {share:.1f}% of total {sales_col}. "
                f"Consider expanding inventory or running promotions for "
                f"**{worst}** (${worst_val:,.0f}) to improve its contribution."
            )
            return _answer(
                f"{best} generated the highest {sales_col}",
                f"${best_val:,.2f} total {sales_col}\n{metrics}",
                insight, "blue"
            )

    # ── best category ─────────────────────────────────────────────────────────
    if any(k in q for k in ["best category", "top category", "category performed",
                             "which category", "category.*highest"]):
        if cat_col and sales_col:
            grp  = df.groupby(cat_col)[sales_col].sum()
            best = grp.idxmax();  best_val = grp.max()
            total = grp.sum();    share = best_val / total * 100 if total else 0
            metrics = "\n".join(f"• {c}: ${v:,.0f} ({v/total*100:.1f}%)"
                                for c, v in grp.sort_values(ascending=False).items())
            insight = (
                f"**{best}** leads with {share:.1f}% of total revenue. "
                f"Focus marketing resources on this category while diversifying "
                f"offerings in lower-performing segments."
            )
            return _answer(
                f"{best} is the top-performing category",
                metrics, insight, "green"
            )

    # ── total revenue / sales ─────────────────────────────────────────────────
    if any(k in q for k in ["total revenue", "total sales", "overall revenue",
                             "overall sales", "revenue total", "sum of sales"]):
        if sales_col:
            total   = df[sales_col].sum()
            avg_txn = df[sales_col].mean()
            records = len(df)
            profit  = df[profit_col].sum() if profit_col else None
            margin  = profit / total * 100 if (profit is not None and total) else None
            metrics = (
                f"• Total {sales_col}: ${total:,.2f}\n"
                f"• Records analysed: {records:,}\n"
                f"• Avg per transaction: ${avg_txn:,.2f}"
            )
            if margin is not None:
                metrics += f"\n• Profit margin: {margin:.1f}%"
            insight = (
                f"Average transaction value of ${avg_txn:,.2f} is a key lever for growth. "
                f"Strategies such as cross-selling or bundle pricing could increase this metric."
            )
            return _answer(f"Total {sales_col}: ${total:,.2f}", metrics, insight, "blue")

    # ── monthly trend ─────────────────────────────────────────────────────────
    if any(k in q for k in ["monthly trend", "month", "trend", "over time",
                             "growth", "show monthly"]):
        if date_col and sales_col:
            temp = df.copy()
            temp[date_col] = pd.to_datetime(temp[date_col], errors="coerce")
            monthly = temp.resample("ME", on=date_col)[sales_col].sum().dropna()
            if len(monthly) >= 2:
                growth_pct, direction = compute_period_growth(df, date_col, sales_col)
                best_m  = monthly.idxmax().strftime("%B %Y")
                worst_m = monthly.idxmin().strftime("%B %Y")
                arrow   = "↑" if direction == "up" else "↓" if direction == "down" else "→"
                metrics = (
                    f"• Period-over-period change: {arrow} {abs(growth_pct):.1f}%\n"
                    f"• Best month: {best_m} (${monthly.max():,.0f})\n"
                    f"• Weakest month: {worst_m} (${monthly.min():,.0f})\n"
                    f"• Monthly average: ${monthly.mean():,.0f}"
                )
                trend_word = "upward" if direction == "up" else "downward" if direction == "down" else "stable"
                insight = (
                    f"The {trend_word} trend ({abs(growth_pct):.1f}% {'growth' if direction=='up' else 'decline'}) "
                    f"suggests {'continued investment in high-performing months and replicating strategies from ' + best_m if direction == 'up' else 'a need for promotional activity during weaker periods such as ' + worst_m}."
                )
                color = "green" if direction == "up" else "orange" if direction == "down" else "blue"
                return _answer(
                    f"{sales_col} {'grew' if direction=='up' else 'declined'} "
                    f"{abs(growth_pct):.1f}% period-over-period",
                    metrics, insight, color
                )

    # ── top 5 / top N products ────────────────────────────────────────────────
    if any(k in q for k in ["top 5", "top five", "top 10", "top ten",
                             "best products", "top products", "show top"]):
        n = 10 if any(k in q for k in ["top 10", "top ten"]) else 5
        if prod_col and sales_col:
            top_df = df.groupby(prod_col)[sales_col].sum().nlargest(n)
            total  = df[sales_col].sum()
            top_share = top_df.sum() / total * 100 if total else 0
            metrics = "\n".join(
                f"• {i+1}. {p}: ${v:,.0f} ({v/total*100:.1f}%)"
                for i, (p, v) in enumerate(top_df.items())
            )
            insight = (
                f"The top {n} products contribute {top_share:.1f}% of total {sales_col}. "
                f"High concentration in top performers can indicate both strength and risk — "
                f"consider diversifying the product portfolio."
            )
            return _answer(f"Top {n} products by {sales_col}", metrics, insight, "purple")

    # ── regional analysis ─────────────────────────────────────────────────────
    if any(k in q for k in ["region", "regional", "area", "territory",
                             "state", "which region", "location"]):
        col = region_col or _guess(cat_cols, ["region", "state", "area", "city"])
        if col and sales_col:
            grp  = df.groupby(col)[sales_col].sum().sort_values(ascending=False)
            best = grp.idxmax();  total = grp.sum()
            metrics = "\n".join(
                f"• {r}: ${v:,.0f} ({v/total*100:.1f}%)"
                for r, v in grp.head(6).items()
            )
            insight = (
                f"**{best}** leads regional performance. "
                f"Underperforming regions should be analysed for demand signals, "
                f"logistical constraints, or competitive pressures."
            )
            return _answer(
                f"{best} is the highest-revenue region",
                metrics, insight, "teal"
            )

    # ── outlier detection ─────────────────────────────────────────────────────
    if any(k in q for k in ["outlier", "anomaly", "unusual", "extreme"]):
        target = _match(q, num_cols)
        if target is None and num_cols:
            target = max(num_cols, key=lambda c: detect_outliers_iqr(df[c].dropna())["count"])
        if target:
            info = detect_outliers_iqr(df[target].dropna())
            if info["count"] == 0:
                return _answer(
                    f"No outliers detected in {target}",
                    f"All values fall within the IQR boundary [{info['lower_bound']} — {info['upper_bound']}].",
                    "The data distribution appears clean for this column.",
                    "green"
                )
            metrics = (
                f"• Outlier count: {info['count']} ({info['pct']}% of values)\n"
                f"• Valid range (IQR): [{info['lower_bound']} — {info['upper_bound']}]\n"
                f"• Smallest outlier: {info['min_outlier']}\n"
                f"• Largest outlier: {info['max_outlier']}"
            )
            insight = (
                f"{info['pct']}% of values in **{target}** are statistical outliers. "
                f"Investigate whether these are data entry errors, exceptional transactions, "
                f"or genuine business anomalies before drawing conclusions."
            )
            return _answer(
                f"{info['count']} outliers found in {target}",
                metrics, insight, "orange"
            )

    # ── average / mean ────────────────────────────────────────────────────────
    if any(k in q for k in ["average", "mean", "avg"]):
        target = _match(q, num_cols)
        if target:
            avg = df[target].mean()
            med = df[target].median()
            skew = "right-skewed" if avg > med * 1.05 else "left-skewed" if avg < med * 0.95 else "symmetric"
            metrics = (
                f"• Mean:   {avg:,.4f}\n"
                f"• Median: {med:,.4f}\n"
                f"• Std Dev: {df[target].std():,.4f}"
            )
            return _answer(
                f"Average {target} is {avg:,.2f}",
                metrics,
                f"The distribution is {skew} (mean {'>' if avg > med else '<'} median). "
                f"This is relevant when choosing statistical methods for further analysis.",
                "blue"
            )
        lines = [f"• {c}: {df[c].mean():,.3f}" for c in num_cols[:8]]
        return _answer("Average values across numeric columns", "\n".join(lines),
                       "These averages provide a baseline for benchmarking individual records.", "blue")

    # ── missing values ────────────────────────────────────────────────────────
    if any(k in q for k in ["missing", "null", "nan", "empty"]):
        total = df.isnull().sum().sum()
        if total == 0:
            return _answer(
                "No missing values detected",
                f"All {df.shape[0]:,} rows × {df.shape[1]} columns are fully populated.",
                "Clean data reduces bias in statistical analysis and model training.",
                "green"
            )
        detail = df.isnull().sum()[df.isnull().sum() > 0].sort_values(ascending=False)
        metrics = "\n".join(f"• {c}: {v} ({v/len(df)*100:.1f}%)" for c, v in detail.items())
        insight = (
            f"Columns with >5% missing data may skew aggregations. "
            f"Consider imputation (mean/median for numeric, mode for categorical) "
            f"or excluding low-coverage columns from key metrics."
        )
        return _answer(f"{total:,} missing values across {len(detail)} column(s)",
                       metrics, insight, "orange")

    # ── duplicates ────────────────────────────────────────────────────────────
    if any(k in q for k in ["duplicate", "repeated"]):
        dup = df.duplicated().sum()
        pct = dup / len(df) * 100
        if dup == 0:
            return _answer("No duplicate rows detected",
                           f"All {len(df):,} records are unique.",
                           "Clean, de-duplicated data ensures accurate aggregation.", "green")
        return _answer(
            f"{dup:,} duplicate rows found",
            f"• Duplicates: {dup:,} ({pct:.1f}% of total)\n• Unique rows: {len(df)-dup:,}",
            "Removing duplicates before analysis prevents double-counting in sums and counts.",
            "orange"
        )

    # ── correlation ───────────────────────────────────────────────────────────
    if any(k in q for k in ["correlat", "relationship", "related"]):
        if len(num_cols) >= 2:
            corr = df[num_cols].corr()
            mask = ~np.eye(len(corr), dtype=bool)
            pairs = corr.where(mask).abs().unstack().dropna().sort_values(ascending=False)
            if not pairs.empty:
                a, b = pairs.index[0]
                val = corr.loc[a, b]
                direction = "positive" if val > 0 else "negative"
                strength = "strong" if abs(val) > 0.7 else "moderate" if abs(val) > 0.4 else "weak"
                top3 = pairs.head(3)
                metrics = "\n".join(
                    f"• {i}: {j} ↔ {k_} ({corr.loc[j,k_]:.3f})"
                    for i, ((j, k_), _) in enumerate(top3.items(), 1)
                )
                insight = (
                    f"A {strength} {direction} correlation (r={val:.3f}) between **{a}** and **{b}** "
                    f"suggests they move {'together' if val > 0 else 'in opposite directions'}. "
                    f"{'This relationship can be leveraged in forecasting models.' if abs(val) > 0.6 else 'Use caution before inferring causation.'}"
                )
                return _answer(f"Strongest correlation: {a} ↔ {b} (r={val:.3f})",
                               metrics, insight, "purple")

    # ── dataset summary ───────────────────────────────────────────────────────
    if any(k in q for k in ["summary", "overview", "describe", "about",
                             "insights", "tell me", "how many rows",
                             "total records", "what insights"]):
        metrics_lines = [
            f"• Rows: {df.shape[0]:,}",
            f"• Columns: {df.shape[1]}",
            f"• Numeric columns: {len(num_cols)}",
            f"• Categorical columns: {len(cat_cols)}",
            f"• Missing values: {df.isnull().sum().sum():,}",
            f"• Duplicate rows: {df.duplicated().sum():,}",
        ]
        if sales_col:
            metrics_lines.append(f"• Total {sales_col}: ${df[sales_col].sum():,.2f}")
        if profit_col:
            margin = df[profit_col].sum() / df[sales_col].sum() * 100 if sales_col and df[sales_col].sum() else 0
            metrics_lines.append(f"• Profit margin: {margin:.1f}%")
        insight = (
            "Start with the KPI Dashboard for high-level metrics, then use the Visualizations "
            "page to explore patterns. The Data Quality tab highlights any data issues "
            "to address before drawing conclusions."
        )
        return _answer(
            f"Dataset: {df.shape[0]:,} rows × {df.shape[1]} columns",
            "\n".join(metrics_lines), insight, "blue"
        )

    # ── profit ────────────────────────────────────────────────────────────────
    if any(k in q for k in ["profit", "margin", "earnings"]):
        if profit_col:
            total_p = df[profit_col].sum()
            avg_p   = df[profit_col].mean()
            margin  = total_p / df[sales_col].sum() * 100 if sales_col and df[sales_col].sum() else 0
            metrics = (
                f"• Total profit: ${total_p:,.2f}\n"
                f"• Average profit per record: ${avg_p:,.2f}\n"
                f"• Profit margin: {margin:.1f}%"
            )
            insight = (
                f"A {margin:.1f}% margin "
                + ("is healthy for retail/distribution." if margin > 20
                   else "suggests room for improvement through cost reduction or pricing strategy.")
            )
            return _answer(f"Total profit: ${total_p:,.2f} ({margin:.1f}% margin)",
                           metrics, insight, "green")

    # ── fallback ──────────────────────────────────────────────────────────────
    suggestions = [
        "Which product generated the highest sales?",
        "Which category performed best?",
        "What is the total revenue?",
        "Show the monthly trend",
        "Show top 5 products",
        "Which region generated the most profit?",
        "Are there any outliers?",
        "What insights can you provide?",
    ]
    metrics = "\n".join(f"• {s}" for s in np.random.choice(suggestions, 4, replace=False))
    return _answer(
        "Question not recognised — try one of these examples",
        metrics,
        "Rephrase your question using keywords like 'highest', 'total', "
        "'trend', 'top 5', 'region', 'outlier', or 'summary'.",
        "blue"
    )


# ── Private helpers ───────────────────────────────────────────────────────────

def _answer(finding: str, metrics: str, insight: str, color: str = "blue") -> StructuredAnswer:
    return {"finding": finding, "metrics": metrics, "insight": insight, "color": color}


def _guess(cols: List[str], keywords: List[str]) -> Optional[str]:
    """Return the first column whose name contains any keyword."""
    for kw in keywords:
        for col in cols:
            if kw.lower() in col.lower():
                return col
    return None


def _match(query: str, cols: List[str]) -> Optional[str]:
    """Return the first column name that appears verbatim in the query."""
    q = query.lower()
    for col in cols:
        if col.lower() in q:
            return col
    for col in cols:
        for word in col.lower().replace("_", " ").split():
            if len(word) > 3 and word in q:
                return col
    return None
