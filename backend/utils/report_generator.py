"""Medical PDF report generator using ReportLab."""

import io
from datetime import datetime
from typing import Optional, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable,
)

# ── Palette ───────────────────────────────────────────────────────────────────
NAVY        = colors.HexColor("#1e3a5f")
BLUE        = colors.HexColor("#2563eb")
PURPLE      = colors.HexColor("#7c3aed")
TEAL        = colors.HexColor("#0891b2")
GREEN       = colors.HexColor("#16a34a")
RED         = colors.HexColor("#dc2626")
ORANGE      = colors.HexColor("#ea580c")
GRAY        = colors.HexColor("#6b7280")
LIGHT_GRAY  = colors.HexColor("#f3f4f6")
WHITE       = colors.white


def _risk_color(level: str):
    lvl = (level or "").lower()
    if lvl in ("high", "cancer"):
        return RED
    if lvl == "medium":
        return ORANGE
    return GREEN


# ── Section header ─────────────────────────────────────────────────────────────
def _section(story, title: str, bg=NAVY):
    tbl = Table(
        [[Paragraph(f'<font color="white"><b>{title}</b></font>',
                    ParagraphStyle("sh", fontSize=11, fontName="Helvetica-Bold",
                                   leading=14))]],
        colWidths=["100%"],
    )
    tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), bg),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING",   (0, 0), (-1, -1), 12),
    ]))
    story.append(Spacer(1, 10))
    story.append(tbl)
    story.append(Spacer(1, 6))


# ── 4-column info table ────────────────────────────────────────────────────────
def _info_table(story, rows: list):
    lbl_style = ParagraphStyle("lbl", fontSize=9,  textColor=GRAY,
                               fontName="Helvetica-Bold")
    val_style = ParagraphStyle("val", fontSize=10, textColor=colors.black)

    data = []
    for row in rows:
        cells = [
            Paragraph(str(row[0]), lbl_style),
            Paragraph(str(row[1]), val_style),
            Paragraph(str(row[2]), lbl_style) if len(row) > 2 else Paragraph("", lbl_style),
            Paragraph(str(row[3]), val_style) if len(row) > 3 else Paragraph("", val_style),
        ]
        data.append(cells)

    tbl = Table(data, colWidths=[4.2*cm, 7.8*cm, 4.2*cm, 5.8*cm])
    tbl.setStyle(TableStyle([
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [WHITE, LIGHT_GRAY]),
        ("TOPPADDING",     (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING",  (0, 0), (-1, -1), 7),
        ("LEFTPADDING",    (0, 0), (-1, -1), 8),
        ("GRID",           (0, 0), (-1, -1), 0.3, colors.lightgrey),
        ("VALIGN",         (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 6))


# ── Status banner ──────────────────────────────────────────────────────────────
def _status_banner(story, text: str, color):
    tbl = Table(
        [[Paragraph(f'<font color="white"><b>{text}</b></font>',
                    ParagraphStyle("sb", fontSize=14, fontName="Helvetica-Bold",
                                   alignment=TA_CENTER, leading=18))]],
        colWidths=["100%"],
    )
    tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), color),
        ("TOPPADDING",    (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 8))


# ── Recommendations ────────────────────────────────────────────────────────────
def _recommendations(image_result, tabular_result) -> List[str]:
    is_cancer  = (image_result   or {}).get("is_cancer", False)
    has_cancer = ((tabular_result or {}).get("binary") or {}).get("has_cancer", False)
    risk_level = ((tabular_result or {}).get("severity") or {}).get("risk_level", "Low")

    if is_cancer or has_cancer:
        return [
            "Immediately consult a pulmonologist or oncologist for professional evaluation.",
            "Schedule a biopsy or PET-CT scan for definitive diagnosis confirmation.",
            "Avoid smoking and all secondhand smoke exposure completely.",
            "Inform close family members — consider genetic screening.",
            "Follow up with repeat imaging every 3 months as advised by your physician.",
            "Discuss potential treatment options (surgery, chemotherapy, immunotherapy, radiation) with your oncologist.",
            "Maintain adequate nutrition and consider consulting a dietitian.",
            "Join a lung cancer support group for emotional and psychological support.",
        ]
    elif (risk_level or "").lower() == "medium":
        return [
            "Schedule a low-dose CT (LDCT) screening within 6 months.",
            "Quit smoking immediately — consider nicotine replacement therapy or prescription aids.",
            "Reduce exposure to air pollution, dust, asbestos, and occupational hazards.",
            "Maintain a diet rich in antioxidants: fruits, vegetables, and whole grains.",
            "Exercise regularly — at least 150 minutes of moderate aerobic activity per week.",
            "Monitor any respiratory symptoms (persistent cough, breathlessness) and report promptly.",
            "Limit alcohol consumption to within recommended guidelines.",
        ]
    else:
        return [
            "Continue annual lung cancer screenings if you are 50+ years old with a smoking history.",
            "Maintain a smoke-free lifestyle and avoid all secondhand smoke exposure.",
            "Stay physically active and maintain a healthy body weight.",
            "Consume a balanced diet with plenty of fruits, vegetables, and lean proteins.",
        ]


# ── Main generator ─────────────────────────────────────────────────────────────
def generate_report(
    patient_info:   dict,
    image_result:   Optional[dict],
    tabular_result: Optional[dict],
    symptoms:       List[str],
) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2*cm,  bottomMargin=2*cm,
    )

    styles  = getSampleStyleSheet()
    body_s  = ParagraphStyle("body",  parent=styles["Normal"], fontSize=10,
                             leading=16, spaceAfter=4)
    disc_s  = ParagraphStyle("disc",  parent=styles["Normal"], fontSize=8,
                             textColor=GRAY, alignment=TA_JUSTIFY, leading=12)
    title_s = ParagraphStyle("title", parent=styles["Title"],  fontSize=22,
                             textColor=NAVY, alignment=TA_CENTER, fontName="Helvetica-Bold",
                             spaceAfter=2)
    sub_s   = ParagraphStyle("sub",   parent=styles["Normal"], fontSize=10,
                             textColor=GRAY, alignment=TA_CENTER, spaceAfter=2)

    report_id   = f"LC-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    report_date = datetime.now().strftime("%B %d, %Y at %I:%M %p")

    story = []

    # ── Header ─────────────────────────────────────────────────────────────────
    story.append(Paragraph("LungGuard AI", title_s))
    story.append(Paragraph("Lung Cancer Risk Assessment Report", sub_s))
    story.append(Paragraph(f"Report ID: {report_id}   |   Generated: {report_date}", sub_s))
    story.append(HRFlowable(width="100%", thickness=2, color=NAVY, spaceAfter=8))

    # ── Patient Information ─────────────────────────────────────────────────────
    _section(story, "PATIENT INFORMATION", NAVY)
    _info_table(story, [
        ["Patient Name", patient_info.get("name", "N/A"),
         "Age",          str(patient_info.get("age", "N/A"))],
        ["Gender",       patient_info.get("gender", "N/A"),
         "Date of Birth",patient_info.get("date_of_birth", "N/A")],
        ["Report Date",  datetime.now().strftime("%Y-%m-%d"),
         "Report ID",    report_id],
    ])

    # ── CT Scan Analysis ────────────────────────────────────────────────────────
    if image_result:
        _section(story, "CT SCAN ANALYSIS", BLUE)

        pred_cls   = image_result.get("predicted_class", "unknown").replace("_", " ").title()
        is_cancer  = image_result.get("is_cancer", False)
        confidence = image_result.get("confidence", 0)
        cancer_p   = image_result.get("cancer_probability", 0)

        _status_banner(
            story,
            "CANCER DETECTED" if is_cancer else "NO CANCER DETECTED",
            RED if is_cancer else GREEN,
        )
        _info_table(story, [
            ["Detected Condition", pred_cls,
             "Confidence Score",   f"{confidence * 100:.1f}%"],
            ["Cancer Probability", f"{cancer_p * 100:.1f}%",
             "Model",              "EfficientNet-B0 (Transfer Learning)"],
        ])

        probs = image_result.get("probabilities", {})
        if probs:
            story.append(Paragraph("<b>Class Probability Breakdown:</b>", body_s))
            rows = [[k.replace("_", " ").title(), f"{v * 100:.1f}%"]
                    for k, v in probs.items()]
            t = Table([["Condition", "Probability"]] + rows,
                      colWidths=[11*cm, 5*cm])
            t.setStyle(TableStyle([
                ("BACKGROUND",    (0, 0), (-1, 0), BLUE),
                ("TEXTCOLOR",     (0, 0), (-1, 0), WHITE),
                ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE",      (0, 0), (-1, -1), 9),
                ("ROWBACKGROUNDS",(0, 1), (-1, -1), [WHITE, LIGHT_GRAY]),
                ("ALIGN",         (1, 0), (1, -1), "CENTER"),
                ("GRID",          (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("TOPPADDING",    (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING",   (0, 0), (-1, -1), 8),
            ]))
            story.append(t)
            story.append(Spacer(1, 6))

    # ── Risk Factor Analysis ────────────────────────────────────────────────────
    if tabular_result:
        binary   = tabular_result.get("binary")   or {}
        severity = tabular_result.get("severity") or {}

        _section(story, "RISK FACTOR ANALYSIS", PURPLE)

        has_cancer = binary.get("has_cancer", False)
        cancer_p   = binary.get("cancer_probability", 0)
        risk_level = severity.get("risk_level", "Unknown")
        sev_conf   = severity.get("confidence", 0)

        _status_banner(
            story,
            f"RISK LEVEL: {risk_level.upper()}",
            _risk_color(risk_level),
        )
        _info_table(story, [
            ["Prediction",         "Cancer" if has_cancer else "No Cancer",
             "Cancer Probability", f"{cancer_p * 100:.1f}%"],
            ["Risk Level",         risk_level,
             "Assessment Confidence", f"{sev_conf * 100:.1f}%"],
        ])

        sev_probs = severity.get("probabilities", {})
        if sev_probs:
            story.append(Paragraph("<b>Risk Level Distribution:</b>", body_s))
            rows = [[k, f"{v * 100:.1f}%"] for k, v in sev_probs.items()]
            t = Table([["Risk Level", "Probability"]] + rows,
                      colWidths=[9*cm, 5*cm])
            t.setStyle(TableStyle([
                ("BACKGROUND",    (0, 0), (-1, 0), PURPLE),
                ("TEXTCOLOR",     (0, 0), (-1, 0), WHITE),
                ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE",      (0, 0), (-1, -1), 9),
                ("ROWBACKGROUNDS",(0, 1), (-1, -1), [WHITE, LIGHT_GRAY]),
                ("ALIGN",         (1, 0), (1, -1), "CENTER"),
                ("GRID",          (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("TOPPADDING",    (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING",   (0, 0), (-1, -1), 8),
            ]))
            story.append(t)
            story.append(Spacer(1, 6))

        top_feats = severity.get("top_risk_factors", [])
        if top_feats:
            story.append(Paragraph("<b>Top Contributing Risk Factors:</b>", body_s))
            feat_rows = []
            for item in top_feats:
                if isinstance(item, (list, tuple)) and len(item) == 2:
                    feat_rows.append([item[0], f"{float(item[1]):.4f}"])
            if feat_rows:
                t = Table([["Risk Factor", "Importance Score"]] + feat_rows,
                          colWidths=[11*cm, 5*cm])
                t.setStyle(TableStyle([
                    ("BACKGROUND",    (0, 0), (-1, 0), GRAY),
                    ("TEXTCOLOR",     (0, 0), (-1, 0), WHITE),
                    ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE",      (0, 0), (-1, -1), 9),
                    ("ROWBACKGROUNDS",(0, 1), (-1, -1), [WHITE, LIGHT_GRAY]),
                    ("ALIGN",         (1, 0), (1, -1), "CENTER"),
                    ("GRID",          (0, 0), (-1, -1), 0.4, colors.lightgrey),
                    ("TOPPADDING",    (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                    ("LEFTPADDING",   (0, 0), (-1, -1), 8),
                ]))
                story.append(t)
                story.append(Spacer(1, 6))

    # ── Reported Symptoms ───────────────────────────────────────────────────────
    _section(story, "REPORTED SYMPTOMS", TEAL)
    if symptoms:
        sym_data = [[Paragraph(f"• {s}", body_s)] for s in symptoms]
        t = Table(sym_data, colWidths=["100%"])
        t.setStyle(TableStyle([
            ("ROWBACKGROUNDS", (0, 0), (-1, -1), [WHITE, LIGHT_GRAY]),
            ("TOPPADDING",     (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING",  (0, 0), (-1, -1), 5),
            ("LEFTPADDING",    (0, 0), (-1, -1), 16),
            ("GRID",           (0, 0), (-1, -1), 0.3, colors.lightgrey),
        ]))
        story.append(t)
    else:
        story.append(Paragraph("No specific symptoms reported.", body_s))

    # ── Prevention & Recommendations ────────────────────────────────────────────
    _section(story, "PREVENTION & RECOMMENDATIONS", GREEN)
    for i, rec in enumerate(_recommendations(image_result, tabular_result), 1):
        story.append(Paragraph(f"<b>{i}.</b> {rec}", body_s))

    # ── Disclaimer ──────────────────────────────────────────────────────────────
    story.append(Spacer(1, 14))
    story.append(HRFlowable(width="100%", thickness=1, color=GRAY))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "<b>Medical Disclaimer:</b> This report is generated by an AI system for informational "
        "purposes only and does not constitute a medical diagnosis. Predictions are based on "
        "statistical models trained on publicly available datasets. This report must not replace "
        "professional medical advice, diagnosis, or treatment. Please consult a qualified "
        "healthcare professional for any medical concerns. Early detection saves lives.",
        disc_s,
    ))

    doc.build(story)
    return buf.getvalue()
