"""
Report Service
Generates professional PDF financial reports using ReportLab.
"""

import os
import json
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY


# ─── Color Palette ────────────────────────────────────────────────────────────
NAVY = colors.HexColor("#0A1628")
BLUE = colors.HexColor("#1E40AF")
LIGHT_BLUE = colors.HexColor("#DBEAFE")
GREEN = colors.HexColor("#065F46")
LIGHT_GREEN = colors.HexColor("#D1FAE5")
RED = colors.HexColor("#991B1B")
LIGHT_RED = colors.HexColor("#FEE2E2")
GRAY = colors.HexColor("#6B7280")
LIGHT_GRAY = colors.HexColor("#F3F4F6")
WHITE = colors.white


def get_styles():
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=28,
        textColor=WHITE,
        alignment=TA_CENTER,
        spaceAfter=6,
        fontName="Helvetica-Bold",
    ))
    styles.add(ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=13,
        textColor=colors.HexColor("#93C5FD"),
        alignment=TA_CENTER,
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        "SectionHeader",
        parent=styles["Heading1"],
        fontSize=14,
        textColor=NAVY,
        fontName="Helvetica-Bold",
        spaceBefore=16,
        spaceAfter=8,
        borderPad=4,
    ))
    styles.add(ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#374151"),
        leading=15,
        spaceAfter=8,
        alignment=TA_JUSTIFY,
    ))
    styles.add(ParagraphStyle(
        "Caption",
        parent=styles["Normal"],
        fontSize=8,
        textColor=GRAY,
        alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        "Metric",
        parent=styles["Normal"],
        fontSize=18,
        textColor=BLUE,
        fontName="Helvetica-Bold",
        alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        "MetricLabel",
        parent=styles["Normal"],
        fontSize=8,
        textColor=GRAY,
        alignment=TA_CENTER,
    ))

    return styles


class ReportService:

    @staticmethod
    def generate_stock_report(
        ticker: str,
        stock_info: dict,
        ratios: dict,
        price_summary: dict,
        ai_analysis: str,
        output_dir: str = "reports",
    ) -> str:
        """Generate a full-page PDF stock analysis report."""
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{ticker}_report_{timestamp}.pdf"
        filepath = os.path.join(output_dir, filename)

        doc = SimpleDocTemplate(
            filepath,
            pagesize=A4,
            rightMargin=0.6 * inch,
            leftMargin=0.6 * inch,
            topMargin=0.5 * inch,
            bottomMargin=0.6 * inch,
        )

        styles = get_styles()
        story = []

        # ── Header Banner ──
        header_data = [[
            Paragraph(f"{ticker}", styles["ReportTitle"]),
        ], [
            Paragraph(stock_info.get("name", ticker), styles["ReportSubtitle"]),
        ], [
            Paragraph(
                f"Financial Analysis Report  |  {stock_info.get('sector', '')}  |  {datetime.now().strftime('%B %d, %Y')}",
                styles["ReportSubtitle"],
            ),
        ]]

        header_table = Table(header_data, colWidths=[7.3 * inch])
        header_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), NAVY),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("TOPPADDING", (0, 0), (-1, 0), 20),
            ("BOTTOMPADDING", (0, -1), (-1, -1), 20),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ]))
        story.append(header_table)
        story.append(Spacer(1, 16))

        # ── Key Metrics Row ──
        price = stock_info.get("current_price", 0)
        change_pct = price_summary.get("total_return_pct", 0)
        vol = price_summary.get("volatility_annualized", 0)
        sharpe = price_summary.get("sharpe_ratio", 0)
        pe = ratios.get("pe_ratio")

        change_color = GREEN if change_pct >= 0 else RED
        change_light = LIGHT_GREEN if change_pct >= 0 else LIGHT_RED
        change_str = f"{'▲' if change_pct >= 0 else '▼'} {abs(change_pct):.1f}%"

        metrics = [
            ("Current Price", f"${price:,.2f}", LIGHT_BLUE),
            ("Period Return", change_str, change_light),
            ("Annualized Vol", f"{vol:.1f}%", LIGHT_GRAY),
            ("Sharpe Ratio", f"{sharpe:.2f}" if sharpe else "N/A", LIGHT_GRAY),
            ("P/E Ratio", f"{pe:.1f}" if pe else "N/A", LIGHT_GRAY),
        ]

        metric_cells = []
        for label, value, bg in metrics:
            cell = Table([
                [Paragraph(value, styles["Metric"])],
                [Paragraph(label, styles["MetricLabel"])],
            ], colWidths=[1.35 * inch])
            cell.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), bg),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("ROUNDEDCORNERS", [6]),
            ]))
            metric_cells.append(cell)

        metrics_table = Table([metric_cells], colWidths=[1.42 * inch] * 5)
        metrics_table.setStyle(TableStyle([
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 3),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ]))
        story.append(metrics_table)
        story.append(Spacer(1, 16))

        # ── AI Analysis ──
        story.append(Paragraph("AI-Powered Analysis", styles["SectionHeader"]))
        story.append(HRFlowable(width="100%", thickness=1, color=BLUE, spaceAfter=8))
        for para in ai_analysis.split("\n\n"):
            if para.strip():
                story.append(Paragraph(para.strip(), styles["Body"]))
        story.append(Spacer(1, 12))

        # ── Financial Ratios Table ──
        story.append(Paragraph("Financial Ratios", styles["SectionHeader"]))
        story.append(HRFlowable(width="100%", thickness=1, color=BLUE, spaceAfter=8))

        ratio_rows = [
            [Paragraph("<b>Valuation</b>", styles["Body"]), "", Paragraph("<b>Profitability</b>", styles["Body"]), ""],
            ["P/E Ratio", _fmt(ratios.get("pe_ratio")), "Profit Margin", _fmt_pct(ratios.get("profit_margin"))],
            ["Forward P/E", _fmt(ratios.get("forward_pe")), "Gross Margin", _fmt_pct(ratios.get("gross_margin"))],
            ["P/B Ratio", _fmt(ratios.get("price_to_book")), "ROE", _fmt_pct(ratios.get("return_on_equity"))],
            ["P/S Ratio", _fmt(ratios.get("price_to_sales")), "ROA", _fmt_pct(ratios.get("return_on_assets"))],
            ["EV/EBITDA", _fmt(ratios.get("ev_to_ebitda")), "Operating Margin", _fmt_pct(ratios.get("operating_margin"))],
            ["", "", "", ""],
            [Paragraph("<b>Liquidity</b>", styles["Body"]), "", Paragraph("<b>Growth</b>", styles["Body"]), ""],
            ["Current Ratio", _fmt(ratios.get("current_ratio")), "Revenue Growth", _fmt_pct(ratios.get("revenue_growth"))],
            ["Quick Ratio", _fmt(ratios.get("quick_ratio")), "Earnings Growth", _fmt_pct(ratios.get("earnings_growth"))],
            ["Debt/Equity", _fmt(ratios.get("debt_to_equity")), "Dividend Yield", _fmt_pct(ratios.get("dividend_yield"))],
        ]

        ratio_table = Table(ratio_rows, colWidths=[1.8 * inch, 1.5 * inch, 1.8 * inch, 1.5 * inch])
        ratio_style = TableStyle([
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#374151")),
            ("ROWBACKGROUNDS", (0, 0), (-1, -1), [WHITE, LIGHT_GRAY]),
            ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#E5E7EB")),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("BACKGROUND", (0, 0), (3, 0), LIGHT_BLUE),
            ("BACKGROUND", (0, 7), (3, 7), LIGHT_BLUE),
        ])
        ratio_table.setStyle(ratio_style)
        story.append(ratio_table)
        story.append(Spacer(1, 16))

        # ── Price Summary Table ──
        story.append(Paragraph("Price Performance Summary", styles["SectionHeader"]))
        story.append(HRFlowable(width="100%", thickness=1, color=BLUE, spaceAfter=8))

        perf_data = [
            ["Start Price", f"${price_summary.get('start_price', 0):,.2f}",
             "End Price", f"${price_summary.get('end_price', 0):,.2f}"],
            ["52W High", f"${price_summary.get('max_price', 0):,.2f}",
             "52W Low", f"${price_summary.get('min_price', 0):,.2f}"],
            ["Avg Price", f"${price_summary.get('avg_price', 0):,.2f}",
             "Max Drawdown", f"{price_summary.get('max_drawdown', 0):.2f}%"],
            ["Avg Daily Vol", f"{price_summary.get('avg_daily_volume', 0):,}",
             "Data Points", str(price_summary.get('data_points', 0))],
        ]

        perf_table = Table(perf_data, colWidths=[1.8 * inch, 1.6 * inch, 1.8 * inch, 1.6 * inch])
        perf_table.setStyle(TableStyle([
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 0), (-1, -1), [WHITE, LIGHT_GRAY]),
            ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#E5E7EB")),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("TEXTCOLOR", (0, 0), (0, -1), GRAY),
            ("TEXTCOLOR", (2, 0), (2, -1), GRAY),
        ]))
        story.append(perf_table)
        story.append(Spacer(1, 16))

        # ── Footer ──
        footer = Table([[
            Paragraph(
                f"Generated by AI Financial Analyst  |  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  |  Data via Yahoo Finance",
                styles["Caption"],
            )
        ]], colWidths=[7.3 * inch])
        footer.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), LIGHT_GRAY),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(footer)

        doc.build(story)
        return filepath


def _fmt(val, decimals=2):
    if val is None:
        return "N/A"
    try:
        return f"{float(val):.{decimals}f}"
    except Exception:
        return str(val)


def _fmt_pct(val):
    if val is None:
        return "N/A"
    try:
        return f"{float(val) * 100:.2f}%"
    except Exception:
        return str(val)
