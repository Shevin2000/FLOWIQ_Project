from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Image,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib import colors


def generate_pdf_report(output_path, dfg_image_path, reports_df):
    """
    Generates a PDF report containing:
    - Process map (AS-IS)
    - Predictive results
    - Prescriptive recommendations
    - Before vs After impact comparison
    """

    # -------------------------------------------------
    # FIX: Convert Path objects to string
    # -------------------------------------------------
    output_path = str(output_path)
    dfg_image_path = str(dfg_image_path)

    styles = getSampleStyleSheet()

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    elements = []

    # =================================================
    # TITLE
    # =================================================
    elements.append(
        Paragraph(
            "<b>FlowIQ – Predictive & Prescriptive Intelligence Report</b>",
            styles["Title"]
        )
    )
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(
        Paragraph(
            "This report presents predictive and prescriptive insights "
            "generated from historical ERP event logs. Recommendations "
            "represent simulated actions for evaluation purposes.",
            styles["Normal"]
        )
    )
    elements.append(Spacer(1, 0.3 * inch))

    # =================================================
    # PROCESS DISCOVERY
    # =================================================
    elements.append(
        Paragraph("<b>1. Process Discovery (AS-IS)</b>", styles["Heading2"])
    )
    elements.append(Spacer(1, 0.2 * inch))

    elements.append(
        Image(
            dfg_image_path,
            width=5.5 * inch,
            height=3.5 * inch,
            kind="proportional"
        )
    )
    elements.append(Spacer(1, 0.3 * inch))

    # =================================================
    # PREDICTIVE & PRESCRIPTIVE RESULTS TABLE
    # =================================================
    elements.append(
        Paragraph("<b>2. Predictive & Prescriptive Results</b>", styles["Heading2"])
    )
    elements.append(Spacer(1, 0.2 * inch))

    main_cols = [
        "case_id",
        "current_activity",
        "risk_level",
        "predicted_remaining_time",
        "recommended_resource",
        "optimized_cost"
    ]

    main_table_data = [main_cols] + reports_df[main_cols].astype(str).values.tolist()

    main_table = Table(main_table_data, repeatRows=1, hAlign="LEFT")
    main_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONT", (0, 0), (-1, 0), "Helvetica-Bold")
        ])
    )

    elements.append(main_table)
    elements.append(Spacer(1, 0.3 * inch))

    # =================================================
    # IMPACT COMPARISON
    # =================================================
    elements.append(
        Paragraph("<b>3. Impact Comparison (Before vs After)</b>", styles["Heading2"])
    )
    elements.append(Spacer(1, 0.2 * inch))

    for _, row in reports_df.iterrows():
        elements.append(
            Paragraph(
                f"<b>Case {row['case_id']}</b><br/>"
                f"Time (Before): {row['before_time']} hrs<br/>"
                f"Time (After): {row['after_time']} hrs<br/>"
                f"Estimated Time Change: {row['time_change']} hrs<br/><br/>"
                f"Cost (Before): {row['before_cost']}<br/>"
                f"Cost (After): {row['after_cost']}<br/>"
                f"Estimated Cost Change: {row['cost_change']}<br/><br/>"
                f"Risk Reason: {row['risk_reason']}<br/>"
                f"Recommended Resource: {row['recommended_resource']}",
                styles["Normal"]
            )
        )
        elements.append(Spacer(1, 0.2 * inch))

    # =================================================
    # BUILD PDF
    # =================================================
    doc.build(elements)
