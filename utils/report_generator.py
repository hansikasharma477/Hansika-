"""
PDF and text report generation for the analytics dashboard.
"""

import pandas as pd
import numpy as np
from datetime import datetime
from fpdf import FPDF
from utils.data_processor import get_data_quality_report, get_descriptive_stats
from utils.analytics import get_outlier_summary, infer_date_column


# ── PDF report ────────────────────────────────────────────────────────────────

class _PDF(FPDF):
    """Custom FPDF subclass with header/footer."""

    def __init__(self, filename: str = "Dataset"):
        super().__init__()
        self.source_filename = filename

    def header(self):
        self.set_fill_color(30, 58, 95)
        self.rect(0, 0, 210, 18, "F")
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(255, 255, 255)
        self.cell(0, 18, "  Data Insights Hub — Analytics Report", align="L")
        self.ln(4)
        self.set_text_color(0, 0, 0)

    def footer(self):
        self.set_y(-14)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(
            0, 10,
            f"Data Insights Hub  |  {self.source_filename}  |  Page {self.page_no()}",
            align="C",
        )

    def section_title(self, text: str):
        self.ln(4)
        self.set_font("Helvetica", "B", 12)
        self.set_fill_color(46, 134, 171)
        self.set_text_color(255, 255, 255)
        self.cell(0, 8, f"  {text}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.ln(2)

    def kv_row(self, label: str, value: str, shade: bool = False):
        if shade:
            self.set_fill_color(240, 244, 248)
        self.set_font("Helvetica", "B", 9)
        self.cell(72, 7, f"  {label}", fill=shade, border=0)
        self.set_font("Helvetica", "", 9)
        self.cell(0, 7, str(value), fill=shade, border=0, new_x="LMARGIN", new_y="NEXT")

    def table_header(self, cols, widths):
        self.set_fill_color(30, 58, 95)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 8)
        for col, w in zip(cols, widths):
            self.cell(w, 7, str(col)[:20], border=0, fill=True)
        self.ln()
        self.set_text_color(0, 0, 0)

    def table_row(self, values, widths, shade: bool = False):
        if shade:
            self.set_fill_color(247, 250, 253)
        self.set_font("Helvetica", "", 8)
        for val, w in zip(values, widths):
            self.cell(w, 6, str(val)[:22], border=0, fill=shade)
        self.ln()


def generate_pdf_report(df: pd.DataFrame, filename: str = "Dataset") -> bytes:
    """Generate a professional PDF analytics report and return bytes."""

    quality = get_data_quality_report(df)
    desc    = get_descriptive_stats(df)
    outlier_df = get_outlier_summary(df)
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols     = df.select_dtypes(include=["object", "category"]).columns.tolist()
    now = datetime.now().strftime("%B %d, %Y  %H:%M")

    pdf = _PDF(filename=filename)
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.add_page()
    pdf.set_left_margin(12)
    pdf.set_right_margin(12)

    # ── Title block ───────────────────────────────────────────────────────────
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(30, 58, 95)
    pdf.cell(0, 12, "Analytics Report", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(90, 100, 110)
    pdf.cell(0, 6, f"Generated: {now}    Source: {filename}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    # ── 1. Dataset overview ───────────────────────────────────────────────────
    pdf.section_title("1. Dataset Overview")
    rows = [
        ("Total Rows",            f"{quality['total_rows']:,}"),
        ("Total Columns",         str(quality["total_columns"])),
        ("Numeric Columns",       str(len(quality["numeric_cols"]))),
        ("Categorical Columns",   str(len(quality["categorical_cols"]))),
        ("Memory Usage",          f"{quality['memory_usage_mb']} MB"),
    ]
    for i, (k, v) in enumerate(rows):
        pdf.kv_row(k, v, shade=(i % 2 == 0))
    pdf.ln(2)

    # ── 2. Data quality ───────────────────────────────────────────────────────
    pdf.section_title("2. Data Quality")
    score = quality["quality_score"]
    score_label = (
        "Excellent" if score >= 90
        else "Good" if score >= 75
        else "Fair" if score >= 50
        else "Needs Improvement"
    )
    rows = [
        ("Quality Score",         f"{score}/100  ({score_label})"),
        ("Missing Values",        f"{quality['missing_cells']:,}  ({quality['missing_pct']}%)"),
        ("Duplicate Rows",        f"{quality['duplicate_rows']:,}  ({quality['duplicate_pct']}%)"),
    ]
    for i, (k, v) in enumerate(rows):
        pdf.kv_row(k, v, shade=(i % 2 == 0))

    if quality["missing_by_column"]:
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(0, 6, "Missing values by column:", new_x="LMARGIN", new_y="NEXT")
        for col, cnt in list(quality["missing_by_column"].items())[:10]:
            pct = quality["missing_pct_by_col"].get(col, 0)
            pdf.set_font("Helvetica", "", 8)
            pdf.cell(0, 5, f"    {col}: {cnt} ({pct}%)", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    # ── 3. Key metrics ────────────────────────────────────────────────────────
    if numeric_cols:
        pdf.section_title("3. Key Metrics")
        cols_hdr = ["Column", "Sum", "Mean", "Min", "Max", "Std Dev"]
        widths   = [50, 30, 28, 26, 26, 26]
        pdf.table_header(cols_hdr, widths)
        for i, col in enumerate(numeric_cols[:10]):
            s = df[col].dropna()
            pdf.table_row([
                col,
                f"{s.sum():,.1f}",
                f"{s.mean():,.3f}",
                f"{s.min():,.3f}",
                f"{s.max():,.3f}",
                f"{s.std():,.3f}",
            ], widths, shade=(i % 2 == 0))
        pdf.ln(2)

    # ── 4. Descriptive statistics ─────────────────────────────────────────────
    if not desc.empty:
        pdf.section_title("4. Descriptive Statistics")
        sel = desc[["mean", "std", "min", "50%", "max", "skewness"]].head(10)
        sel.columns = ["Mean", "Std Dev", "Min", "Median", "Max", "Skewness"]
        cols_hdr = ["Column"] + list(sel.columns)
        widths   = [46, 28, 26, 22, 22, 22, 20]
        pdf.table_header(cols_hdr, widths)
        for i, (idx, row) in enumerate(sel.iterrows()):
            pdf.table_row(
                [str(idx)[:20]] + [f"{v:.3f}" if pd.notnull(v) else "—" for v in row],
                widths,
                shade=(i % 2 == 0),
            )
        pdf.ln(2)

    # ── 5. Outlier analysis ───────────────────────────────────────────────────
    if not outlier_df.empty:
        pdf.section_title("5. Outlier Analysis (IQR Method)")
        cols_hdr = ["Column", "Count", "Pct", "Lower", "Upper"]
        widths   = [50, 22, 22, 36, 36]
        pdf.table_header(cols_hdr, widths)
        for i, row in outlier_df.iterrows():
            pdf.table_row(
                [row["Column"], str(row["Outlier Count"]), row["Outlier %"],
                 str(row["Lower Bound"]), str(row["Upper Bound"])],
                widths,
                shade=(i % 2 == 0),
            )
        pdf.ln(2)

    # ── 6. Category distributions ─────────────────────────────────────────────
    if cat_cols:
        pdf.section_title("6. Top Category Distributions")
        for col in cat_cols[:4]:
            vc = df[col].value_counts().head(8)
            pdf.set_font("Helvetica", "B", 9)
            pdf.cell(0, 6, f"  {col}:", new_x="LMARGIN", new_y="NEXT")
            for j, (val, cnt) in enumerate(vc.items()):
                pct = round(cnt / len(df) * 100, 1)
                pdf.set_font("Helvetica", "", 8)
                if j % 2 == 0:
                    pdf.set_fill_color(247, 250, 253)
                pdf.cell(0, 5,
                         f"    {str(val):<32}  {cnt:>6} records  ({pct}%)",
                         fill=(j % 2 == 0),
                         new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)

    # ── Footer note ───────────────────────────────────────────────────────────
    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(
        0, 6,
        "Developed using Python, Pandas, Plotly and Streamlit  |  Data Insights Hub",
        align="C",
    )

    return bytes(pdf.output())


# ── Plain-text fallback (kept for backwards compat) ───────────────────────────

def generate_report(df: pd.DataFrame, filename: str = "dataset") -> bytes:
    """Generate a plain-text analytics report."""
    quality = get_data_quality_report(df)
    desc    = get_descriptive_stats(df)
    now     = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols     = df.select_dtypes(include=["object", "category"]).columns.tolist()

    lines = [
        "=" * 70,
        "          DATA INSIGHTS HUB — ANALYTICS REPORT",
        "=" * 70,
        f"  Generated  : {now}",
        f"  Source     : {filename}",
        f"  Quality Score: {quality['quality_score']}/100",
        "=" * 70,
        "",
        "1. DATASET OVERVIEW",
        "-" * 40,
        f"  Rows          : {quality['total_rows']:,}",
        f"  Columns       : {quality['total_columns']}",
        f"  Missing Values: {quality['missing_cells']:,} ({quality['missing_pct']}%)",
        f"  Duplicate Rows: {quality['duplicate_rows']:,} ({quality['duplicate_pct']}%)",
        f"  Memory        : {quality['memory_usage_mb']} MB",
    ]

    if not desc.empty:
        lines += ["", "2. DESCRIPTIVE STATISTICS", "-" * 40, desc.to_string()]

    if numeric_cols:
        lines += ["", "3. KEY METRICS", "-" * 40]
        for col in numeric_cols[:8]:
            s = df[col].dropna()
            lines.append(
                f"  {col:<28} sum={s.sum():>14,.2f}  mean={s.mean():>10,.3f}"
                f"  min={s.min():>10,.3f}  max={s.max():>10,.3f}"
            )

    lines += [
        "", "=" * 70,
        "  Developed using Python, Pandas, Plotly and Streamlit",
        "=" * 70,
    ]
    return "\n".join(lines).encode("utf-8")
