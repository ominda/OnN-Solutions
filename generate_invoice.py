import json
import os
from datetime import date
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph,
    Spacer, Image, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_RIGHT, TA_LEFT, TA_CENTER

from config import BUSINESS, INVOICE, BANK

# ── Colours ──────────────────────────────────
PRIMARY   = colors.HexColor("#1B3A6B")   # dark blue  — used for text/borders only
SECONDARY = colors.HexColor("#EAF0FB")   # very light blue — alternating rows / panels
ACCENT    = colors.HexColor("#D6E4F7")   # light blue — ship-to panel
TEXT      = colors.HexColor("#1A1A1A")   # near-black body text
MUTED     = colors.HexColor("#5A6A72")   # grey for sub-info
WHITE     = colors.white
HEADER_BG = colors.HexColor("#1B3A6B")   # kept for table column headers (white text on this is fine)
PANEL_BG  = colors.HexColor("#EAF0FB")   # light panel background


def get_next_invoice_number():
    counter_path = os.path.join(
        os.path.dirname(__file__), INVOICE["counter_file"]
    )
    count = 1
    if os.path.exists(counter_path):
        with open(counter_path, "r") as f:
            count = int(f.read().strip()) + 1
    with open(counter_path, "w") as f:
        f.write(str(count))
    return f"{INVOICE['invoice_prefix']}-{count:04d}"


def load_invoice_data(json_path):
    with open(json_path, "r") as f:
        return json.load(f)


def build_invoice(json_path="invoice_data.json"):
    data       = load_invoice_data(json_path)
    inv_number = get_next_invoice_number()
    inv_date   = date.today().strftime("%d %B %Y")

    output_dir = os.path.join(os.path.dirname(__file__), INVOICE["output_folder"])
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, f"{inv_number}.pdf")

    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        leftMargin=15*mm, rightMargin=15*mm,
        topMargin=12*mm, bottomMargin=15*mm
    )

    styles = getSampleStyleSheet()
    story  = []

    # ── Helper styles ─────────────────────────
    def style(name, **kw):
        return ParagraphStyle(name, **kw)

    s_biz_name  = style("BizName",  fontSize=13, textColor=PRIMARY,  fontName="Helvetica-Bold", leading=16)
    s_biz_info  = style("BizInfo",  fontSize=8,  textColor=MUTED,    leading=13)
    s_inv_title = style("InvTitle", fontSize=16, textColor=PRIMARY,  fontName="Helvetica-Bold", alignment=TA_LEFT)
    s_inv_lbl   = style("InvLbl",   fontSize=8,  textColor=MUTED,    alignment=TA_RIGHT, leading=13)
    s_inv_val   = style("InvVal",   fontSize=9,  textColor=TEXT,     fontName="Helvetica-Bold", alignment=TA_RIGHT, leading=13)
    s_value     = style("Value",    fontSize=9,  textColor=TEXT,     leading=13)
    s_section   = style("Section",  fontSize=8,  textColor=WHITE,    fontName="Helvetica-Bold")
    s_note      = style("Note",     fontSize=8,  textColor=MUTED,    leading=12)

    cur = INVOICE["currency"]

    # ── HEADER ────────────────────────────────
    logo_path = os.path.join(os.path.dirname(__file__), INVOICE["logo_path"])
    logo_cell = Image(logo_path, width=55*mm, height=28*mm, kind="proportional") \
                if os.path.exists(logo_path) else Paragraph("", styles["Normal"])

    biz_block = [
        Paragraph(BUSINESS["name"],    s_biz_name),
        Paragraph(BUSINESS["address"], s_biz_info),
        Paragraph(f'Tel: {BUSINESS["phone"]}  |  {BUSINESS["email"]}', s_biz_info),
        Paragraph(f'Web: {BUSINESS["website"]}', s_biz_info),
        Paragraph(f'Tax Reg: {BUSINESS["tax_no"]}', s_biz_info),
    ]

    # Left block: INVOICE title + meta
    inv_meta_rows = [
        [Paragraph("Invoice #", s_inv_lbl), Paragraph(inv_number,               s_inv_val)],
        [Paragraph("Date",      s_inv_lbl), Paragraph(inv_date,                 s_inv_val)],
        [Paragraph("Terms",     s_inv_lbl), Paragraph(INVOICE["payment_terms"], s_inv_val)],
    ]
    inv_meta_table = Table(inv_meta_rows, colWidths=[18*mm, 44*mm])
    inv_meta_table.setStyle(TableStyle([
        ("ALIGN",        (0, 0), (-1, -1), "RIGHT"),
        ("VALIGN",       (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING",   (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 2),
        ("LEFTPADDING",  (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))

    inv_block = [
        Paragraph("INVOICE", s_inv_title),
        Spacer(1, 2*mm),
        inv_meta_table,
    ]

    # Layout: INVOICE (left) | logo (centre) | biz info (right)
    header_table = Table(
        [[inv_block, logo_cell, biz_block]],
        colWidths=[75*mm, 40*mm, 70*mm]
    )
    header_table.setStyle(TableStyle([
        ("VALIGN",       (0, 0), (-1, -1), "TOP"),
        ("ALIGN",        (0, 0), (0,  0),  "LEFT"),
        ("ALIGN",        (1, 0), (1,  0),  "CENTER"),
        ("ALIGN",        (2, 0), (2,  0),  "RIGHT"),
        ("BACKGROUND",   (0, 0), (0,  0),  PANEL_BG),
        ("ROUNDEDCORNERS", [4]),
        ("LEFTPADDING",  (0, 0), (0, 0), 8),
        ("RIGHTPADDING", (0, 0), (0, 0), 8),
        ("TOPPADDING",   (0, 0), (0, 0), 8),
        ("BOTTOMPADDING",(0, 0), (0, 0), 8),
        ("LEFTPADDING",  (1, 0), (1, 0), 4),
        ("RIGHTPADDING", (1, 0), (1, 0), 4),
        ("TOPPADDING",   (1, 0), (1, 0), 0),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 6*mm))

    # ── BILL TO / SHIP TO ─────────────────────
    s_section_dark = style("SectionDark", fontSize=8, textColor=PRIMARY, fontName="Helvetica-Bold")

    def address_block(title, info):
        return [
            Paragraph(title, s_section_dark),
            Spacer(1, 2*mm),
            Paragraph(f'<b>{info["name"]}</b>', s_value),
            Paragraph(info["address"],           s_value),
            Paragraph(info["email"],             s_value),
        ]

    bill = address_block("  BILL TO", data["customer"]["bill_to"])
    ship = address_block("  SHIP TO", data["customer"]["ship_to"])

    addr_table = Table([[bill, ship]], colWidths=[92*mm, 93*mm])
    addr_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (0, 0), PANEL_BG),
        ("BACKGROUND",   (1, 0), (1, 0), ACCENT),
        ("ROUNDEDCORNERS", [4]),
        ("VALIGN",       (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING",  (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING",   (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 8),
    ]))
    story.append(addr_table)
    story.append(Spacer(1, 6*mm))

    # ── ITEMS TABLE ───────────────────────────
    col_headers = ["#", "Description", "Qty", f"Unit Price ({cur})", f"Amount ({cur})"]
    rows = [col_headers]

    subtotal = 0.0
    for i, item in enumerate(data["items"], 1):
        amount = item["quantity"] * item["unit_price"]
        subtotal += amount
        rows.append([
            str(i),
            item["description"],
            str(item["quantity"]),
            f'{item["unit_price"]:,.2f}',
            f'{amount:,.2f}',
        ])

    discount_pct = data.get("discount_percent", 0)
    discount_amt = subtotal * (discount_pct / 100)
    taxable      = subtotal - discount_amt
    tax_amt      = taxable * INVOICE["tax_rate"]
    total        = taxable + tax_amt

    items_table = Table(rows, colWidths=[10*mm, 85*mm, 15*mm, 35*mm, 35*mm])
    items_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0),  HEADER_BG),
        ("TEXTCOLOR",    (0, 0), (-1, 0),  WHITE),
        ("FONTNAME",     (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, 0),  9),
        ("ALIGN",        (2, 0), (-1, -1), "RIGHT"),
        ("ALIGN",        (0, 0), (0, -1),  "CENTER"),
        ("FONTSIZE",     (0, 1), (-1, -1), 9),
        ("TEXTCOLOR",    (0, 1), (-1, -1), TEXT),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, SECONDARY]),
        ("GRID",         (0, 0), (-1, -1), 0.4, colors.HexColor("#D5D8DC")),
        ("TOPPADDING",   (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 5),
        ("LEFTPADDING",  (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 4*mm))

    # ── TOTALS ────────────────────────────────
    tax_label = f"Tax ({int(INVOICE['tax_rate']*100)}%)"
    totals_data = [
        ["Subtotal",                    f"{cur} {subtotal:,.2f}"],
        [f"Discount ({discount_pct}%)", f"- {cur} {discount_amt:,.2f}"],
        [tax_label,                     f"{cur} {tax_amt:,.2f}"],
        ["TOTAL DUE",                   f"{cur} {total:,.2f}"],
    ]

    totals_table = Table(totals_data, colWidths=[130*mm, 50*mm])
    totals_table.setStyle(TableStyle([
        ("ALIGN",        (0, 0), (-1, -1), "RIGHT"),
        ("FONTSIZE",     (0, 0), (-1, -1), 9),
        ("TEXTCOLOR",    (0, 0), (-1, 2),  TEXT),
        ("FONTNAME",     (0, 3), (-1, 3),  "Helvetica-Bold"),
        ("BACKGROUND",   (0, 3), (-1, 3),  HEADER_BG),
        ("TEXTCOLOR",    (0, 3), (-1, 3),  WHITE),
        ("FONTSIZE",     (0, 3), (-1, 3),  11),
        ("TOPPADDING",   (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("LINEABOVE",    (0, 3), (-1, 3),  1, HEADER_BG),
    ]))
    story.append(totals_table)
    story.append(Spacer(1, 6*mm))

    # ── BANK DETAILS + NOTES ──────────────────
    bank_lines = [
        Paragraph("BANK DETAILS", s_section_dark),
        Spacer(1, 2*mm),
        Paragraph(f'Bank: {BANK["bank_name"]}',               s_value),
        Paragraph(f'Account Name: {BANK["account_name"]}',    s_value),
        Paragraph(f'Account No: {BANK["account_number"]}',    s_value),
        Paragraph(f'Branch: {BANK["branch"]} ({BANK["branch_code"]})', s_value),
        Paragraph(f'SWIFT/BIC: {BANK["swift_bic"]}',          s_value),
    ]

    notes_lines = [
        Paragraph("NOTES", s_section_dark),
        Spacer(1, 2*mm),
        Paragraph(data.get("notes", ""), s_note),
    ]

    footer_table = Table([[bank_lines, notes_lines]], colWidths=[92*mm, 93*mm])
    footer_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (0, 0), PANEL_BG),
        ("BACKGROUND",   (1, 0), (1, 0), SECONDARY),
        ("ROUNDEDCORNERS", [4]),
        ("VALIGN",       (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING",  (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING",   (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 8),
    ]))
    story.append(footer_table)

    doc.build(story)
    print(f"Invoice saved: {output_path}")


if __name__ == "__main__":
    build_invoice("invoice_data.json")
