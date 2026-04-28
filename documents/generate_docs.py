"""
VeriTrade - Document Generator
Generates all 6 sample shipping documents as realistic PDFs
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.pdfgen import canvas
import os

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "samples")
os.makedirs(OUTPUT_DIR, exist_ok=True)

def draw_border(c, width, height):
    c.setStrokeColor(colors.HexColor("#1a3a6b"))
    c.setLineWidth(2)
    c.rect(10*mm, 10*mm, width - 20*mm, height - 20*mm)
    c.setLineWidth(0.5)
    c.setStrokeColor(colors.HexColor("#3a6abf"))
    c.rect(12*mm, 12*mm, width - 24*mm, height - 24*mm)

def make_header_style():
    return ParagraphStyle('header', fontName='Helvetica-Bold', fontSize=18,
                          textColor=colors.HexColor("#1a3a6b"), spaceAfter=2)

def make_sub_style():
    return ParagraphStyle('sub', fontName='Helvetica', fontSize=9,
                          textColor=colors.HexColor("#555555"), spaceAfter=1)

def make_label_style():
    return ParagraphStyle('label', fontName='Helvetica-Bold', fontSize=8,
                          textColor=colors.HexColor("#1a3a6b"))

def make_value_style():
    return ParagraphStyle('value', fontName='Helvetica', fontSize=9,
                          textColor=colors.black)

def make_title_style():
    return ParagraphStyle('title', fontName='Helvetica-Bold', fontSize=22,
                          textColor=colors.HexColor("#1a3a6b"), alignment=TA_CENTER, spaceAfter=4)

def make_small_style():
    return ParagraphStyle('small', fontName='Helvetica', fontSize=7.5,
                          textColor=colors.HexColor("#777777"))

# ─────────────────────────────────────────────
# INVOICE 1 — Electronics (Brightlink → Nordic Tech)
# ─────────────────────────────────────────────
def gen_invoice_electronics():
    path = os.path.join(OUTPUT_DIR, "invoice_electronics_00042.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm,
                            topMargin=20*mm, bottomMargin=20*mm)
    s = getSampleStyleSheet()
    elems = []

    # Header row
    header_data = [
        [Paragraph("<font color='#1a3a6b' size=20><b>COMMERCIAL INVOICE</b></font>", s['Normal']),
         Paragraph("<font color='#1a3a6b' size=9><b>Shenzhen Brightlink Electronics Co., Ltd.</b><br/>"
                   "Building 7, Longhua Science Park<br/>Shenzhen, Guangdong 518109, China<br/>"
                   "GSTIN: 91440300MA5DE3J72X<br/>Tel: +86 755 8800 1234<br/>"
                   "export@brightlink.cn | www.brightlink.cn</font>", s['Normal'])]
    ]
    t = Table(header_data, colWidths=[95*mm, 80*mm])
    t.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LINEBELOW', (0,0), (-1,-1), 1.5, colors.HexColor("#1a3a6b")),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    elems.append(t)
    elems.append(Spacer(1, 6*mm))

    # Invoice meta
    meta = [
        [Paragraph("<b>INVOICE NUMBER</b>", make_label_style()), Paragraph("00042", make_value_style()),
         Paragraph("<b>DATE OF ISSUE</b>", make_label_style()), Paragraph("03/10/2025", make_value_style())],
        [Paragraph("<b>HS CODE</b>", make_label_style()), Paragraph("8518.30.00", make_value_style()),
         Paragraph("<b>TERMS</b>", make_label_style()), Paragraph("FOB Shenzhen", make_value_style())],
    ]
    mt = Table(meta, colWidths=[40*mm, 55*mm, 40*mm, 40*mm])
    mt.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f0f4ff")),
        ('GRID', (0,0), (-1,-1), 0.3, colors.HexColor("#c0cfe8")),
        ('PADDING', (0,0), (-1,-1), 4),
    ]))
    elems.append(mt)
    elems.append(Spacer(1, 5*mm))

    # Bill to
    bill_data = [
        [Paragraph("<b>BILLED TO</b>", make_label_style()),
         Paragraph("<b>SHIP TO / CONSIGNEE</b>", make_label_style())],
        [Paragraph("Nordic Tech Distributors AB<br/>Kungsgatan 45<br/>Stockholm 111 43, Sweden<br/>Tel: +46 8 555 0192", make_value_style()),
         Paragraph("Same as Billed To<br/>Delivery Terms: FOB Shenzhen<br/>Payment: LC at Sight", make_value_style())],
    ]
    bt = Table(bill_data, colWidths=[87*mm, 88*mm])
    bt.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#1a3a6b")),
        ('INNERGRID', (0,0), (-1,-1), 0.3, colors.HexColor("#cccccc")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#dce8f5")),
        ('PADDING', (0,0), (-1,-1), 5),
    ]))
    elems.append(bt)
    elems.append(Spacer(1, 5*mm))

    # Items table
    items_header = [["#", "DESCRIPTION", "UNIT COST", "QTY", "AMOUNT"]]
    items = [
        ["1", "Wireless BT Earbuds BT-Pro X7 (ANC) — Model: BPX7-ANC-BLK", "$28.50", "500", "$14,250.00"],
        ["2", "Charging Cases for BT-Pro X7 — Compatible USB-C", "$4.20", "500", "$2,100.00"],
        ["3", "USB-C Cables (1m, braided) — 3A Fast Charge", "$1.80", "200", "$360.00"],
        ["4", "Foam Ear Tips – Replacement Pack (3 sizes)", "$0.90", "300", "$270.00"],
    ]
    summary = [
        ["", "", "", "Subtotal", "$16,980.00"],
        ["", "", "", "Discount", "($250.00)"],
        ["", "", "", "Tax Rate (5.0%)", "$836.50"],
        ["", "", "", Paragraph("<b>INVOICE TOTAL</b>", make_label_style()), Paragraph("<b>$17,566.50</b>", make_label_style())],
    ]
    all_rows = items_header + items + summary
    it = Table(all_rows, colWidths=[8*mm, 95*mm, 22*mm, 15*mm, 25*mm])
    it.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1a3a6b")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 8),
        ('ALIGN', (2,0), (-1,-1), 'RIGHT'),
        ('ALIGN', (3,0), (3,-1), 'CENTER'),
        ('FONTSIZE', (0,1), (-1,-1), 8.5),
        ('ROWBACKGROUNDS', (0,1), (-1, len(items)), [colors.white, colors.HexColor("#f5f8ff")]),
        ('GRID', (0,0), (-1, len(items)), 0.3, colors.HexColor("#cccccc")),
        ('LINEABOVE', (0, len(items)+1), (-1, len(items)+1), 1, colors.HexColor("#1a3a6b")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 4),
    ]))
    elems.append(it)
    elems.append(Spacer(1, 8*mm))

    # Footer
    elems.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1a3a6b")))
    elems.append(Spacer(1, 3*mm))
    elems.append(Paragraph("Payment via LC at Sight. Goods dispatched FOB Shenzhen. This invoice is generated for customs declaration purposes.", make_small_style()))
    elems.append(Spacer(1, 5*mm))
    elems.append(Paragraph("Authorized Signatory: ___________________________     Stamp:", make_small_style()))

    doc.build(elems)
    print(f"✅ Generated: {path}")
    return path


# ─────────────────────────────────────────────
# INVOICE 2 — Garments (Tiruppur → Casa Moda)
# ─────────────────────────────────────────────
def gen_invoice_garments():
    path = os.path.join(OUTPUT_DIR, "invoice_garments_00043.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm,
                            topMargin=20*mm, bottomMargin=20*mm)
    s = getSampleStyleSheet()
    elems = []

    header_data = [
        [Paragraph("<font color='#1a3a6b' size=20><b>COMMERCIAL INVOICE</b></font>", s['Normal']),
         Paragraph("<font color='#1a3a6b' size=9><b>Tiruppur Garments Export Pvt. Ltd.</b><br/>"
                   "Plot 12, SIDCO Industrial Estate<br/>Tiruppur, Tamil Nadu 641604, India<br/>"
                   "GSTIN: 33AACCT1234A1Z5<br/>Tel: +91 421 222 5678<br/>"
                   "exports@tiruppur-garments.in</font>", s['Normal'])]
    ]
    t = Table(header_data, colWidths=[95*mm, 80*mm])
    t.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LINEBELOW', (0,0), (-1,-1), 1.5, colors.HexColor("#1a3a6b")),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8)]))
    elems.append(t)
    elems.append(Spacer(1, 6*mm))

    meta = [
        [Paragraph("<b>INVOICE NUMBER</b>", make_label_style()), Paragraph("00043", make_value_style()),
         Paragraph("<b>DATE OF ISSUE</b>", make_label_style()), Paragraph("03/18/2025", make_value_style())],
        [Paragraph("<b>HS CODE</b>", make_label_style()), Paragraph("6109.10.00", make_value_style()),
         Paragraph("<b>TERMS</b>", make_label_style()), Paragraph("CFR Genoa", make_value_style())],
    ]
    mt = Table(meta, colWidths=[40*mm, 55*mm, 40*mm, 40*mm])
    mt.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f0f4ff")),
        ('GRID', (0,0), (-1,-1), 0.3, colors.HexColor("#c0cfe8")), ('PADDING', (0,0), (-1,-1), 4)]))
    elems.append(mt)
    elems.append(Spacer(1, 5*mm))

    bill_data = [
        [Paragraph("<b>BILLED TO</b>", make_label_style()), Paragraph("<b>PAYMENT TERMS</b>", make_label_style())],
        [Paragraph("Casa Moda S.p.A.<br/>Via della Moda 88<br/>Milan 20121, Italy<br/>Tel: +39 02 8765 4321", make_value_style()),
         Paragraph("TT 30% advance, balance before shipment.<br/>CFR Genoa, Italy.<br/>Tax Rate: 0.0% (Export)", make_value_style())],
    ]
    bt = Table(bill_data, colWidths=[87*mm, 88*mm])
    bt.setStyle(TableStyle([('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#1a3a6b")),
        ('INNERGRID', (0,0), (-1,-1), 0.3, colors.HexColor("#cccccc")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#dce8f5")), ('PADDING', (0,0), (-1,-1), 5)]))
    elems.append(bt)
    elems.append(Spacer(1, 5*mm))

    items_header = [["#", "DESCRIPTION", "UNIT COST", "QTY", "AMOUNT"]]
    items = [
        ["1", "100% Cotton T-Shirts – White (S/M/L/XL) — Export Quality", "$4.75", "1200", "$5,700.00"],
        ["2", "100% Cotton T-Shirts – Black (S/M/L/XL) — Export Quality", "$4.75", "800", "$3,800.00"],
        ["3", "Cotton Polo Shirts – Navy Blue — Pique Knit", "$6.50", "400", "$2,600.00"],
        ["4", "Packaging & Labelling Charges — Per Unit", "$0.30", "2400", "$720.00"],
    ]
    summary = [
        ["", "", "", "Subtotal", "$12,820.00"],
        ["", "", "", "Discount", "($180.00)"],
        ["", "", "", "Tax (0.0%)", "$0.00"],
        ["", "", "", Paragraph("<b>INVOICE TOTAL</b>", make_label_style()), Paragraph("<b>$12,640.00</b>", make_label_style())],
    ]
    it = Table(items_header + items + summary, colWidths=[8*mm, 95*mm, 22*mm, 15*mm, 25*mm])
    it.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1a3a6b")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white), ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 8), ('ALIGN', (2,0), (-1,-1), 'RIGHT'),
        ('FONTSIZE', (0,1), (-1,-1), 8.5),
        ('ROWBACKGROUNDS', (0,1), (-1, len(items)), [colors.white, colors.HexColor("#f5f8ff")]),
        ('GRID', (0,0), (-1, len(items)), 0.3, colors.HexColor("#cccccc")),
        ('LINEABOVE', (0, len(items)+1), (-1, len(items)+1), 1, colors.HexColor("#1a3a6b")),
        ('TOPPADDING', (0,0), (-1,-1), 4), ('BOTTOMPADDING', (0,0), (-1,-1), 4), ('LEFTPADDING', (0,0), (-1,-1), 4),
    ]))
    elems.append(it)
    elems.append(Spacer(1, 8*mm))
    elems.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1a3a6b")))
    elems.append(Spacer(1, 3*mm))
    elems.append(Paragraph("TT 30% advance, balance before shipment. CFR Genoa. All goods conform to EU textile standards.", make_small_style()))
    elems.append(Spacer(1, 5*mm))
    elems.append(Paragraph("Authorized Signatory: ___________________________     Stamp:", make_small_style()))
    doc.build(elems)
    print(f"✅ Generated: {path}")
    return path


# ─────────────────────────────────────────────
# INVOICE 3 — Heavy Machinery
# ─────────────────────────────────────────────
def gen_invoice_machinery():
    path = os.path.join(OUTPUT_DIR, "invoice_machinery_0000087.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm,
                            topMargin=20*mm, bottomMargin=20*mm)
    s = getSampleStyleSheet()
    elems = []

    elems.append(Paragraph("COMMERCIAL INVOICE", make_title_style()))
    elems.append(Spacer(1, 3*mm))

    from_to = [
        [Paragraph("<b>FROM (VENDOR)</b>", make_label_style()), Paragraph("<b>BILL TO (CONSIGNEE)</b>", make_label_style())],
        [Paragraph("Gulf Construction Equipment LLC<br/>Jebel Ali Free Zone<br/>Dubai, UAE — P.O. Box 17988<br/>UAE VAT Reg: 100234567890003", make_value_style()),
         Paragraph("Petroleo Nacional S.A.<br/>Paseo de la Reforma 265<br/>Cuauhtemoc, Mexico City 06500<br/>Mexico RFC: PNA-920401-AB3", make_value_style())],
    ]
    ft = Table(from_to, colWidths=[87*mm, 88*mm])
    ft.setStyle(TableStyle([('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#1a3a6b")),
        ('INNERGRID', (0,0), (-1,-1), 0.3, colors.HexColor("#cccccc")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#dce8f5")), ('PADDING', (0,0), (-1,-1), 5)]))
    elems.append(ft)
    elems.append(Spacer(1, 4*mm))

    meta = [
        ["Invoice No:", "0000087", "Date:", "03/05/2025"],
        ["Due Date:", "04/04/2025", "HS Code:", "8429.52.00"],
        ["Payment Terms:", "Irrevocable LC", "Incoterms:", "CIF Mexico City"],
    ]
    mt = Table(meta, colWidths=[30*mm, 65*mm, 25*mm, 55*mm])
    mt.setStyle(TableStyle([('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'), ('FONTNAME', (2,0), (2,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8.5), ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8f9ff")),
        ('GRID', (0,0), (-1,-1), 0.3, colors.HexColor("#c0cfe8")), ('PADDING', (0,0), (-1,-1), 4)]))
    elems.append(mt)
    elems.append(Spacer(1, 5*mm))

    items_header = [["ITEM", "DESCRIPTION", "QTY", "UNIT PRICE", "TAX", "AMOUNT"]]
    items = [
        ["A", "Hydraulic Excavator CAT 320 GC – 20T Class\nPrime mover, diesel, EU Stage V compliant", "2", "$185,000.00", "0%", "$370,000.00"],
        ["B", "Extended Warranty Package (2 Year)\nCovers all mechanical & hydraulic systems", "2", "$8,500.00", "0%", "$17,000.00"],
        ["C", "Spare Parts Kit – Tier 4 Final Engine\nOEM certified replacement parts kit", "4", "$3,200.00", "0%", "$12,800.00"],
        ["D", "International Freight & Insurance\nCIF Mexico City — All risk marine insurance", "1", "$9,800.00", "0%", "$9,800.00"],
        ["E", "Pre-Shipment Inspection Fee\nThird party inspection by SGS", "1", "$750.00", "0%", "$750.00"],
    ]
    summary = [["", "", "", "", "TOTAL", Paragraph("<b>$410,350.00</b>", make_label_style())]]
    it = Table(items_header + items + summary, colWidths=[10*mm, 80*mm, 12*mm, 28*mm, 12*mm, 28*mm])
    it.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1a3a6b")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white), ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 8), ('ALIGN', (2,0), (-1,-1), 'RIGHT'),
        ('FONTSIZE', (0,1), (-1,-1), 8),
        ('ROWBACKGROUNDS', (0,1), (-1, len(items)), [colors.white, colors.HexColor("#f5f8ff")]),
        ('GRID', (0,0), (-1, len(items)), 0.3, colors.HexColor("#cccccc")),
        ('LINEABOVE', (0, len(items)+1), (-1, len(items)+1), 1.5, colors.HexColor("#1a3a6b")),
        ('TOPPADDING', (0,0), (-1,-1), 4), ('BOTTOMPADDING', (0,0), (-1,-1), 4), ('LEFTPADDING', (0,0), (-1,-1), 4),
    ]))
    elems.append(it)
    elems.append(Spacer(1, 5*mm))
    elems.append(Paragraph("NOTES: Payment via Irrevocable LC. Delivery ETA: 45 days after LC confirmation. Goods covered by comprehensive marine insurance.", make_small_style()))
    elems.append(Spacer(1, 5*mm))
    elems.append(Paragraph("Authorized Signatory: ___________________________     Company Stamp:", make_small_style()))
    doc.build(elems)
    print(f"✅ Generated: {path}")
    return path


# ─────────────────────────────────────────────
# INVOICE 4 — Pharmaceuticals (Cipla → Kenya)
# ─────────────────────────────────────────────
def gen_invoice_pharma():
    path = os.path.join(OUTPUT_DIR, "invoice_pharma_0000088.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm,
                            topMargin=20*mm, bottomMargin=20*mm)
    s = getSampleStyleSheet()
    elems = []

    header_data = [
        [Paragraph("<font color='#1a3a6b' size=20><b>PHARMACEUTICAL INVOICE</b></font>", s['Normal']),
         Paragraph("<font color='#1a3a6b' size=9><b>Cipla Limited</b><br/>"
                   "Cipla House, Peninsula Business Park<br/>Mumbai 400013, India<br/>"
                   "WHO-GMP Certified | Drug Lic: MFG/KD/G/0344<br/>"
                   "GSTIN: 27AAACB5910N1Z4</font>", s['Normal'])]
    ]
    t = Table(header_data, colWidths=[95*mm, 80*mm])
    t.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LINEBELOW', (0,0), (-1,-1), 1.5, colors.HexColor("#1a3a6b")),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8)]))
    elems.append(t)
    elems.append(Spacer(1, 5*mm))

    elems.append(Paragraph("⚠  TEMPERATURE-CONTROLLED PHARMACEUTICAL SHIPMENT — STORE BELOW 25°C", 
                            ParagraphStyle('warn', fontName='Helvetica-Bold', fontSize=8,
                                           textColor=colors.HexColor("#cc3300"), backColor=colors.HexColor("#fff0ed"))))
    elems.append(Spacer(1, 4*mm))

    meta = [
        [Paragraph("<b>INVOICE NUMBER</b>", make_label_style()), Paragraph("0000088", make_value_style()),
         Paragraph("<b>DATE</b>", make_label_style()), Paragraph("03/22/2025", make_value_style())],
        [Paragraph("<b>DUE DATE</b>", make_label_style()), Paragraph("04/21/2025", make_value_style()),
         Paragraph("<b>HS CODE</b>", make_label_style()), Paragraph("3004.20.00", make_value_style())],
    ]
    mt = Table(meta, colWidths=[40*mm, 55*mm, 40*mm, 40*mm])
    mt.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f0f4ff")),
        ('GRID', (0,0), (-1,-1), 0.3, colors.HexColor("#c0cfe8")), ('PADDING', (0,0), (-1,-1), 4)]))
    elems.append(mt)
    elems.append(Spacer(1, 4*mm))

    bill_data = [
        [Paragraph("<b>BILLED TO / CONSIGNEE</b>", make_label_style()), Paragraph("<b>REGULATORY INFO</b>", make_label_style())],
        [Paragraph("Kenya Pharma Distributors Ltd.<br/>Industrial Area, Enterprise Road<br/>Nairobi 00506, Kenya<br/>KEPHIs Reg: PD-KE-2024-0441", make_value_style()),
         Paragraph("WHO-GMP Certificate: Valid to 2026<br/>Batch COA: Enclosed<br/>NAFDAC Approval: NFD/2024/0091<br/>Cold Chain: Required (2–8°C transit)", make_value_style())],
    ]
    bt = Table(bill_data, colWidths=[87*mm, 88*mm])
    bt.setStyle(TableStyle([('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#1a3a6b")),
        ('INNERGRID', (0,0), (-1,-1), 0.3, colors.HexColor("#cccccc")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#dce8f5")), ('PADDING', (0,0), (-1,-1), 5)]))
    elems.append(bt)
    elems.append(Spacer(1, 5*mm))

    items_header = [["ITEM", "DESCRIPTION", "QTY", "UNIT PRICE", "TAX", "AMOUNT"]]
    items = [
        ["A", "Azithromycin 500mg Tablets – WHO GMP\nBatch: AZI-2025-03 | Exp: 09/2027", "50,000", "$0.42", "0%", "$21,000.00"],
        ["B", "Metformin HCl 500mg Tablets – WHO GMP\nBatch: MET-2025-02 | Exp: 08/2027", "20,000", "$0.08", "0%", "$1,600.00"],
        ["C", "Paracetamol 500mg Tablets\nBatch: PAR-2025-03 | Exp: 12/2027", "30,000", "$0.03", "0%", "$900.00"],
        ["D", "Cold Chain Packaging & Handling\nValidated thermal packaging — 72hr rated", "1", "$450.00", "0%", "$450.00"],
        ["E", "Airfreight BOM → NBO (Cold Chain Freight)\nAir India Cargo, validated cold chain", "1", "$1,200.00", "0%", "$1,200.00"],
    ]
    summary = [["", "", "", "", "TOTAL", Paragraph("<b>$25,150.00</b>", make_label_style())]]
    it = Table(items_header + items + summary, colWidths=[10*mm, 80*mm, 18*mm, 22*mm, 10*mm, 25*mm])
    it.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1a3a6b")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white), ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 8), ('ALIGN', (2,0), (-1,-1), 'RIGHT'),
        ('FONTSIZE', (0,1), (-1,-1), 8),
        ('ROWBACKGROUNDS', (0,1), (-1, len(items)), [colors.white, colors.HexColor("#f5f8ff")]),
        ('GRID', (0,0), (-1, len(items)), 0.3, colors.HexColor("#cccccc")),
        ('LINEABOVE', (0, len(items)+1), (-1, len(items)+1), 1.5, colors.HexColor("#1a3a6b")),
        ('TOPPADDING', (0,0), (-1,-1), 4), ('BOTTOMPADDING', (0,0), (-1,-1), 4), ('LEFTPADDING', (0,0), (-1,-1), 4),
    ]))
    elems.append(it)
    elems.append(Spacer(1, 5*mm))
    elems.append(Paragraph("Temperature-controlled shipment. Store below 25°C. Batch COA enclosed. Complies with WHO guidelines.", make_small_style()))
    elems.append(Spacer(1, 5*mm))
    elems.append(Paragraph("Authorized Signatory: ___________________________     Company Stamp:", make_small_style()))
    doc.build(elems)
    print(f"✅ Generated: {path}")
    return path


# ─────────────────────────────────────────────
# INVOICE 5 — Canada Customs Invoice (Siemens)
# ─────────────────────────────────────────────
def gen_canada_customs_siemens():
    path = os.path.join(OUTPUT_DIR, "canada_customs_invoice_INV2031.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=15*mm, rightMargin=15*mm,
                            topMargin=15*mm, bottomMargin=15*mm)
    s = getSampleStyleSheet()
    elems = []

    # Official header
    header = Table([
        [Paragraph("<b>Revenue Canada – Customs and Excise</b>", 
                   ParagraphStyle('rch', fontName='Helvetica-Bold', fontSize=10, textColor=colors.HexColor("#8B0000"))),
         Paragraph("<b>CANADA CUSTOMS INVOICE<br/>FACTURE DES DOUANES CANADIENNES</b>",
                   ParagraphStyle('cch', fontName='Helvetica-Bold', fontSize=11, textColor=colors.HexColor("#1a3a6b"), alignment=TA_CENTER))]
    ], colWidths=[80*mm, 100*mm])
    header.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LINEBELOW', (0,0), (-1,-1), 2, colors.HexColor("#8B0000")),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    elems.append(header)
    elems.append(Spacer(1, 4*mm))

    fields = [
        [Paragraph("1. Vendor (Name and Address) / Vendeur", make_label_style()),
         Paragraph("2. Date of Direct Shipment / Date d'expédition", make_label_style()),
         Paragraph("Invoice No / Numéro de facture", make_label_style())],
        [Paragraph("Siemens AG Industrial Division<br/>Werner-von-Siemens-Str. 1<br/>Munich 80333, Germany<br/>VAT: DE 129 274 202", make_value_style()),
         Paragraph("2025-03-12", make_value_style()),
         Paragraph("INV-2031", make_value_style())],
        [Paragraph("4. Consignee / Destinataire", make_label_style()),
         Paragraph("7. Country of Origin / Pays d'origine", make_label_style()),
         Paragraph("8. Transport Mode", make_label_style())],
        [Paragraph("Petroleo Nacional S.A.<br/>Paseo de la Reforma 265<br/>Mexico City 06500, Mexico", make_value_style()),
         Paragraph("Germany", make_value_style()),
         Paragraph("Sea – Port of Bremen, Germany", make_value_style())],
        [Paragraph("9. Conditions of Sale / Conditions de vente", make_label_style()),
         Paragraph("10. Currency / Monnaie", make_label_style()),
         Paragraph("3. Other References", make_label_style())],
        [Paragraph("CIF Veracruz – Letter of Credit at Sight", make_value_style()),
         Paragraph("USD", make_value_style()),
         Paragraph("PO#: MX-2025-0042 | BKG-7731", make_value_style())],
    ]
    ft = Table(fields, colWidths=[65*mm, 55*mm, 60*mm])
    ft.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#888888")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#dce8f5")),
        ('BACKGROUND', (0,2), (-1,2), colors.HexColor("#dce8f5")),
        ('BACKGROUND', (0,4), (-1,4), colors.HexColor("#dce8f5")),
        ('FONTSIZE', (0,0), (-1,-1), 8.5),
        ('PADDING', (0,0), (-1,-1), 4),
    ]))
    elems.append(ft)
    elems.append(Spacer(1, 3*mm))

    items_header = [["No. Pkgs", "Specification of Commodities (Description / Marks / Numbers)", "Qty", "Unit Price", "Total"]]
    items = [
        ["5", "High-Voltage Switchgear Assembly 33kV\nType 8DA10 with integrated control panel\nWooden crates, Marks: SIE-MX-001 to 005\nHS Code: 8537.20.91", "5 Units", "USD 42,000.00", "USD 210,000.00"],
    ]
    weights = [
        ["", "Net Weight: 4,250 kg   |   Gross Weight: 4,680 kg", "", "Invoice Total", "USD 210,000.00"],
        ["", Paragraph("<i>Transport charges (included): USD 3,200.00 | Export packing: USD 480.00</i>", make_small_style()), "", "Grand Total", Paragraph("<b>USD 210,000.00</b>", make_label_style())],
    ]
    it = Table(items_header + items + weights, colWidths=[20*mm, 85*mm, 18*mm, 28*mm, 28*mm])
    it.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1a3a6b")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white), ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8), ('ALIGN', (2,0), (-1,-1), 'RIGHT'),
        ('GRID', (0,0), (-1, len(items)), 0.5, colors.HexColor("#aaaaaa")),
        ('LINEABOVE', (0, len(items)+1), (-1, len(items)+1), 1, colors.HexColor("#1a3a6b")),
        ('TOPPADDING', (0,0), (-1,-1), 4), ('BOTTOMPADDING', (0,0), (-1,-1), 4), ('LEFTPADDING', (0,0), (-1,-1), 4),
    ]))
    elems.append(it)
    elems.append(Spacer(1, 5*mm))
    elems.append(Paragraph("DEPARTMENT OF NATIONAL REVENUE – CUSTOMS AND EXCISE | MINISTÈRE DU REVENU NATIONAL – DOUANES ET ACCISE",
                            ParagraphStyle('footer', fontName='Helvetica-Bold', fontSize=7, textColor=colors.HexColor("#8B0000"), alignment=TA_CENTER)))
    elems.append(Spacer(1, 3*mm))
    elems.append(Paragraph("Authorized by: ___________________________     Signature & Stamp:", make_small_style()))
    doc.build(elems)
    print(f"✅ Generated: {path}")
    return path


# ─────────────────────────────────────────────
# INVOICE 6 — Canada Customs Invoice (LG Innotek)
# ─────────────────────────────────────────────
def gen_canada_customs_lg():
    path = os.path.join(OUTPUT_DIR, "canada_customs_invoice_INV2033.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=15*mm, rightMargin=15*mm,
                            topMargin=15*mm, bottomMargin=15*mm)
    s = getSampleStyleSheet()
    elems = []

    header = Table([
        [Paragraph("<b>Revenue Canada – Customs and Excise</b>",
                   ParagraphStyle('rch', fontName='Helvetica-Bold', fontSize=10, textColor=colors.HexColor("#8B0000"))),
         Paragraph("<b>CANADA CUSTOMS INVOICE<br/>FACTURE DES DOUANES CANADIENNES</b>",
                   ParagraphStyle('cch', fontName='Helvetica-Bold', fontSize=11, textColor=colors.HexColor("#1a3a6b"), alignment=TA_CENTER))]
    ], colWidths=[80*mm, 100*mm])
    header.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LINEBELOW', (0,0), (-1,-1), 2, colors.HexColor("#8B0000")), ('BOTTOMPADDING', (0,0), (-1,-1), 5)]))
    elems.append(header)
    elems.append(Spacer(1, 4*mm))

    fields = [
        [Paragraph("1. Vendor / Vendeur", make_label_style()),
         Paragraph("2. Date of Direct Shipment", make_label_style()),
         Paragraph("Invoice No", make_label_style())],
        [Paragraph("LG Innotek Co., Ltd.<br/>26 Magokjungang 10-ro<br/>Gangseo-gu, Seoul 07796<br/>South Korea", make_value_style()),
         Paragraph("2025-03-25", make_value_style()),
         Paragraph("INV-2033", make_value_style())],
        [Paragraph("4. Consignee / Destinataire", make_label_style()),
         Paragraph("7. Country of Origin", make_label_style()),
         Paragraph("8. Transport Mode", make_label_style())],
        [Paragraph("Foxconn Technology Group<br/>No. 2 Zihyou Street<br/>Tucheng District, New Taipei City 236<br/>Taiwan", make_value_style()),
         Paragraph("South Korea", make_value_style()),
         Paragraph("Air – Incheon International Airport", make_value_style())],
        [Paragraph("9. Conditions of Sale", make_label_style()),
         Paragraph("10. Currency", make_label_style()),
         Paragraph("3. References", make_label_style())],
        [Paragraph("FOB Incheon – Telegraphic Transfer", make_value_style()),
         Paragraph("USD", make_value_style()),
         Paragraph("PO#: TW-2025-0118 | BKG-8844", make_value_style())],
    ]
    ft = Table(fields, colWidths=[65*mm, 55*mm, 60*mm])
    ft.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#888888")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#dce8f5")),
        ('BACKGROUND', (0,2), (-1,2), colors.HexColor("#dce8f5")),
        ('BACKGROUND', (0,4), (-1,4), colors.HexColor("#dce8f5")),
        ('FONTSIZE', (0,0), (-1,-1), 8.5), ('PADDING', (0,0), (-1,-1), 4),
    ]))
    elems.append(ft)
    elems.append(Spacer(1, 3*mm))

    items_header = [["No. Pkgs", "Specification of Commodities", "Qty", "Unit Price", "Total"]]
    items = [
        ["200", "108MP OIS Smartphone Camera Modules\nModel: LGCK-108-OIS\nCartons, Marks: LGI-TWN-001 to 200\nHS Code: 8525.80.30", "20,000 pcs", "USD 18.75", "USD 375,000.00"],
    ]
    weights = [
        ["", "Net Weight: 240 kg   |   Gross Weight: 268 kg", "", "Invoice Total", "USD 375,000.00"],
        ["", Paragraph("<i>Transport charges: USD 1,850.00 | Export packing: USD 220.00</i>", make_small_style()), "", "Grand Total", Paragraph("<b>USD 375,000.00</b>", make_label_style())],
    ]
    it = Table(items_header + items + weights, colWidths=[20*mm, 85*mm, 18*mm, 28*mm, 28*mm])
    it.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1a3a6b")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white), ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8), ('ALIGN', (2,0), (-1,-1), 'RIGHT'),
        ('GRID', (0,0), (-1, len(items)), 0.5, colors.HexColor("#aaaaaa")),
        ('LINEABOVE', (0, len(items)+1), (-1, len(items)+1), 1, colors.HexColor("#1a3a6b")),
        ('TOPPADDING', (0,0), (-1,-1), 4), ('BOTTOMPADDING', (0,0), (-1,-1), 4), ('LEFTPADDING', (0,0), (-1,-1), 4),
    ]))
    elems.append(it)
    elems.append(Spacer(1, 5*mm))
    elems.append(Paragraph("DEPARTMENT OF NATIONAL REVENUE – CUSTOMS AND EXCISE | MINISTÈRE DU REVENU NATIONAL – DOUANES ET ACCISE",
                            ParagraphStyle('footer', fontName='Helvetica-Bold', fontSize=7, textColor=colors.HexColor("#8B0000"), alignment=TA_CENTER)))
    elems.append(Spacer(1, 3*mm))
    elems.append(Paragraph("Authorized by: ___________________________     Signature & Stamp:", make_small_style()))
    doc.build(elems)
    print(f"✅ Generated: {path}")
    return path


# ─────────────────────────────────────────────
# BILL OF LADING
# ─────────────────────────────────────────────
def gen_bill_of_lading():
    path = os.path.join(OUTPUT_DIR, "bill_of_lading_BL2024-0847.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=15*mm, rightMargin=15*mm,
                            topMargin=15*mm, bottomMargin=15*mm)
    s = getSampleStyleSheet()
    elems = []

    hdr = Table([
        [Paragraph("<b>NCN INTERNATIONAL., JSC</b><br/><font size=8>INTERNATIONAL TRANSPORT &amp; AGENCIES</font>",
                   ParagraphStyle('ncn', fontName='Helvetica-Bold', fontSize=13, textColor=colors.HexColor("#1a3a6b"))),
         Paragraph("<b>OCEAN BILL OF LADING</b><br/><font size=9 color='#8B0000'>ORIGINAL</font>",
                   ParagraphStyle('obl', fontName='Helvetica-Bold', fontSize=16, textColor=colors.HexColor("#1a3a6b"), alignment=TA_CENTER)),
         Paragraph("Bill of Lading No:<br/><b>BL2024-0847</b><br/>Manifest No: MNF-2024-4412",
                   ParagraphStyle('bln', fontName='Helvetica', fontSize=9, alignment=TA_RIGHT))]
    ], colWidths=[65*mm, 70*mm, 45*mm])
    hdr.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LINEBELOW', (0,0), (-1,-1), 2, colors.HexColor("#1a3a6b")), ('BOTTOMPADDING', (0,0), (-1,-1), 6)]))
    elems.append(hdr)
    elems.append(Spacer(1, 4*mm))

    fields1 = [
        [Paragraph("<b>SHIPPER (Complete Name/Street Address)</b>", make_label_style()),
         Paragraph("<b>EXPORT REFERENCES</b>", make_label_style())],
        [Paragraph("XYZ Traders Ltd.<br/>Building 3, Longhua Industrial Zone<br/>Guangzhou, Guangdong 510000, China<br/>Tel: +86 20 8800 4567<br/>Email: exports@xyztraders.cn", make_value_style()),
         Paragraph("PO#: IND-2024-0847<br/>Contract: CTR-XYZ-2024-112<br/>Booking Ref: BKG-NCN-9901<br/>LC No: LC-HDFC-2024-88741", make_value_style())],
        [Paragraph("<b>CONSIGNEE (Complete Name/Street Address)</b>", make_label_style()),
         Paragraph("<b>FORWARDING AGENT (References)</b>", make_label_style())],
        [Paragraph("Mumbai Imports Pvt. Ltd.<br/>Plot 44, JNPT Special Economic Zone<br/>Navi Mumbai, Maharashtra 400707, India<br/>IEC: 3306014789 | GSTIN: 27AABCM3421G1ZK", make_value_style()),
         Paragraph("FastFreight Global Logistics<br/>Guangzhou Branch<br/>Licence: NVO-CNAT-2024-044<br/>Tel: +86 20 9900 1122", make_value_style())],
        [Paragraph("<b>NOTIFY PARTY (Complete Name/Street Address)</b>", make_label_style()),
         Paragraph("<b>POINT AND COUNTRY OF ORIGIN</b>", make_label_style())],
        [Paragraph("Mumbai Imports Pvt. Ltd.<br/>(Same as Consignee)<br/>Also notify: HDFC Bank Ltd., Trade Finance Dept.<br/>Mumbai 400001, India", make_value_style()),
         Paragraph("Guangzhou, China<br/>Country of Origin: CHINA<br/>HS Code: 6404.11.90<br/>Certificate of Origin: CO-2024-GZ-0988", make_value_style())],
    ]
    f1t = Table(fields1, colWidths=[93*mm, 90*mm])
    f1t.setStyle(TableStyle([('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#dce8f5")),
        ('BACKGROUND', (0,2), (-1,2), colors.HexColor("#dce8f5")),
        ('BACKGROUND', (0,4), (-1,4), colors.HexColor("#dce8f5")),
        ('FONTSIZE', (0,0), (-1,-1), 8.5), ('PADDING', (0,0), (-1,-1), 4)]))
    elems.append(f1t)
    elems.append(Spacer(1, 3*mm))

    fields2 = [
        [Paragraph("<b>PRE-CARRIAGE BY (MODE)</b>", make_label_style()),
         Paragraph("<b>PLACE OF RECEIPT</b>", make_label_style()),
         Paragraph("<b>FOR DELIVERY APPLY TO</b>", make_label_style())],
        [Paragraph("Road", make_value_style()),
         Paragraph("Guangzhou ICD, China", make_value_style()),
         Paragraph("NCN International Mumbai Office\nTel: +91 22 6600 9900", make_value_style())],
        [Paragraph("<b>VESSEL / VOYAGE</b>", make_label_style()),
         Paragraph("<b>PORT OF LOADING</b>", make_label_style()),
         Paragraph("<b>PORT OF DISCHARGE</b>", make_label_style())],
        [Paragraph("MV COSCO GUANGZHOU / VOY 124E", make_value_style()),
         Paragraph("⚠  LOS ANGELES, USA", 
                   ParagraphStyle('warn2', fontName='Helvetica-Bold', fontSize=9, textColor=colors.HexColor("#cc3300"))),
         Paragraph("NHAVA SHEVA (JNPT), INDIA", make_value_style())],
        [Paragraph("<b>PLACE OF DELIVERY</b>", make_label_style()),
         Paragraph("<b>LADEN ON BOARD DATE</b>", make_label_style()),
         Paragraph("<b>PLACE AND DATE OF ISSUE</b>", make_label_style())],
        [Paragraph("Mumbai, India", make_value_style()),
         Paragraph("14 October 2024", make_value_style()),
         Paragraph("Guangzhou, China\n14 October 2024", make_value_style())],
    ]
    f2t = Table(fields2, colWidths=[60*mm, 60*mm, 63*mm])
    f2t.setStyle(TableStyle([('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#dce8f5")),
        ('BACKGROUND', (0,2), (-1,2), colors.HexColor("#dce8f5")),
        ('BACKGROUND', (0,4), (-1,4), colors.HexColor("#dce8f5")),
        ('FONTSIZE', (0,0), (-1,-1), 8.5), ('PADDING', (0,0), (-1,-1), 4)]))
    elems.append(f2t)
    elems.append(Spacer(1, 3*mm))

    elems.append(Paragraph("PARTICULARS DECLARED BY THE MERCHANT", 
                            ParagraphStyle('pmh', fontName='Helvetica-Bold', fontSize=9, 
                                           textColor=colors.HexColor("#1a3a6b"), alignment=TA_CENTER)))
    elems.append(Spacer(1, 2*mm))

    cargo = [
        [Paragraph("<b>MARKS &amp; NUMBERS /\nCONTAINER &amp; SEAL NOS.</b>", make_label_style()),
         Paragraph("<b>NUMBER &amp; DESCRIPTION OF PACKAGES AND GOODS</b>", make_label_style()),
         Paragraph("<b>GROSS WEIGHT</b>", make_label_style()),
         Paragraph("<b>MEASUREMENT</b>", make_label_style())],
        [Paragraph("Container: CSQU3054383\nSeal: NCN-88441\nMarks: MIPL/IND/847\nCtns: 1–34", make_value_style()),
         Paragraph("34 Cartons\nNike Air Max 270 Athletic Footwear\nHS Code: 6404.11.90\nModel: AM270-ASSORTED\nSizes: US 6–12 — 340 Pairs total\nCountry of Manufacture: China (per COO)\n\n⚠  NOTE: Commercial Invoice declares 100 pcs only", 
                   ParagraphStyle('cargo', fontName='Helvetica', fontSize=8.5,
                                  textColor=colors.black)),
         Paragraph("Net: 238 kg\nGross: 272 kg", make_value_style()),
         Paragraph("14.2 CBM\n1×20' FCL", make_value_style())],
    ]
    ct = Table(cargo, colWidths=[38*mm, 95*mm, 25*mm, 25*mm])
    ct.setStyle(TableStyle([('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1a3a6b")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTSIZE', (0,0), (-1,-1), 8.5), ('PADDING', (0,0), (-1,-1), 4),
        ('VALIGN', (0,0), (-1,-1), 'TOP')]))
    elems.append(ct)
    elems.append(Spacer(1, 3*mm))

    freight = [
        [Paragraph("<b>FREIGHT / CHARGES</b>", make_label_style()),
         Paragraph("<b>PREPAID</b>", make_label_style()),
         Paragraph("<b>COLLECT</b>", make_label_style()),
         Paragraph("<b>TOTAL FREIGHT</b>", make_label_style()),
         Paragraph("<b>NO. OF ORIGINAL B/L</b>", make_label_style())],
        [Paragraph("Ocean Freight (FCL 20')", make_value_style()),
         Paragraph("USD 1,200.00", make_value_style()),
         "", Paragraph("USD 1,200.00", make_value_style()),
         Paragraph("THREE (3)", make_value_style())],
        [Paragraph("Origin Charges", make_value_style()),
         Paragraph("USD 350.00", make_value_style()),
         "", "", ""],
    ]
    ft2 = Table(freight, colWidths=[50*mm, 35*mm, 30*mm, 35*mm, 35*mm])
    ft2.setStyle(TableStyle([('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#dce8f5")),
        ('FONTSIZE', (0,0), (-1,-1), 8.5), ('PADDING', (0,0), (-1,-1), 4)]))
    elems.append(ft2)
    elems.append(Spacer(1, 5*mm))

    sig = Table([
        [Paragraph("NCN INTERNATIONAL., JSC<br/><br/>AS AGENT<br/><br/>Stamp &amp; Signature of the Carrier or its agent<br/>___________________________",
                   ParagraphStyle('sig', fontName='Helvetica', fontSize=9, textColor=colors.HexColor("#1a3a6b")))]
    ], colWidths=[180*mm])
    sig.setStyle(TableStyle([('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#1a3a6b")), ('PADDING', (0,0), (-1,-1), 8)]))
    elems.append(sig)

    doc.build(elems)
    print(f"✅ Generated: {path}")
    return path


# ─────────────────────────────────────────────
# PACKING LIST
# ─────────────────────────────────────────────
def gen_packing_list():
    path = os.path.join(OUTPUT_DIR, "packing_list_PL2024-0847.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm,
                            topMargin=20*mm, bottomMargin=20*mm)
    s = getSampleStyleSheet()
    elems = []

    elems.append(Paragraph("PACKING LIST", make_title_style()))
    elems.append(Spacer(1, 3*mm))

    meta = [
        [Paragraph("<b>Packing List No:</b>", make_label_style()), Paragraph("PL2024-0847", make_value_style()),
         Paragraph("<b>Date:</b>", make_label_style()), Paragraph("10 October 2024", make_value_style())],
        [Paragraph("<b>Invoice Ref:</b>", make_label_style()), Paragraph("INV-XYZ-2024-0847", make_value_style()),
         Paragraph("<b>B/L Ref:</b>", make_label_style()), Paragraph("BL2024-0847", make_value_style())],
        [Paragraph("<b>Exporter:</b>", make_label_style()), Paragraph("XYZ Traders Ltd., Guangzhou, China", make_value_style()),
         Paragraph("<b>Consignee:</b>", make_label_style()), Paragraph("Mumbai Imports Pvt. Ltd., India", make_value_style())],
        [Paragraph("<b>Port of Loading:</b>", make_label_style()), Paragraph("Los Angeles, USA", make_value_style()),
         Paragraph("<b>Port of Discharge:</b>", make_label_style()), Paragraph("Nhava Sheva (JNPT), India", make_value_style())],
    ]
    mt = Table(meta, colWidths=[38*mm, 55*mm, 30*mm, 52*mm])
    mt.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f0f4ff")),
        ('GRID', (0,0), (-1,-1), 0.3, colors.HexColor("#c0cfe8")), ('PADDING', (0,0), (-1,-1), 4),
        ('FONTSIZE', (0,0), (-1,-1), 8.5)]))
    elems.append(mt)
    elems.append(Spacer(1, 5*mm))

    items_header = [["Ctn No.", "Description of Goods", "Qty (pcs)", "Net Wt (kg)", "Gross Wt (kg)", "CBM"]]
    items = []
    for i in range(1, 35):
        items.append([str(i), f"Nike Air Max 270 — Assorted Sizes (US 6–12)\nModel: AM270-ASSORTED | Color: Multi", "10", f"{6.8:.1f}", f"{7.9:.1f}", "0.42"])

    # Just show first 10 for readability, then summary
    display_items = items[:10]
    display_items.append(["11–34", "Nike Air Max 270 — (Continued, 24 cartons)", "240", "163.2", "189.6", "10.08"])

    summary = [
        [Paragraph("<b>TOTALS</b>", make_label_style()), "",
         Paragraph("<b>340 pcs</b>", make_label_style()),
         Paragraph("<b>238 kg</b>", make_label_style()),
         Paragraph("<b>272 kg</b>", make_label_style()),
         Paragraph("<b>14.2 CBM</b>", make_label_style())],
    ]

    it = Table(items_header + display_items + summary, colWidths=[15*mm, 82*mm, 22*mm, 22*mm, 22*mm, 15*mm])
    it.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1a3a6b")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white), ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8), ('ALIGN', (2,0), (-1,-1), 'RIGHT'),
        ('ROWBACKGROUNDS', (0,1), (-1, len(display_items)), [colors.white, colors.HexColor("#f5f8ff")]),
        ('GRID', (0,0), (-1, len(display_items)), 0.3, colors.HexColor("#cccccc")),
        ('LINEABOVE', (0, len(display_items)+1), (-1, len(display_items)+1), 1.5, colors.HexColor("#1a3a6b")),
        ('BACKGROUND', (0, len(display_items)+1), (-1, len(display_items)+1), colors.HexColor("#dce8f5")),
        ('TOPPADDING', (0,0), (-1,-1), 4), ('BOTTOMPADDING', (0,0), (-1,-1), 4), ('LEFTPADDING', (0,0), (-1,-1), 4),
    ]))
    elems.append(it)
    elems.append(Spacer(1, 5*mm))
    elems.append(Paragraph("Container: CSQU3054383 | Seal: NCN-88441 | 1×20' FCL", make_small_style()))
    elems.append(Spacer(1, 5*mm))
    elems.append(Paragraph("Prepared by: ___________________________     Authorized Signatory: ___________________________", make_small_style()))
    doc.build(elems)
    print(f"✅ Generated: {path}")
    return path


# ─────────────────────────────────────────────
# CERTIFICATE OF ORIGIN
# ─────────────────────────────────────────────
def gen_certificate_of_origin():
    path = os.path.join(OUTPUT_DIR, "certificate_of_origin_CO2024-0847.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm,
                            topMargin=20*mm, bottomMargin=20*mm)
    s = getSampleStyleSheet()
    elems = []

    elems.append(Paragraph("CERTIFICATE OF ORIGIN", make_title_style()))
    elems.append(Paragraph("Form A — Generalized System of Preferences",
                            ParagraphStyle('sub2', fontName='Helvetica', fontSize=10, textColor=colors.HexColor("#555"), alignment=TA_CENTER)))
    elems.append(Spacer(1, 5*mm))

    top = [
        [Paragraph("<b>1. Goods consigned from (Exporter's business name, address, country)</b>", make_label_style()),
         Paragraph("<b>Reference No:</b> CO-2024-GZ-0988", make_value_style())],
        [Paragraph("XYZ Traders Ltd.\nBuilding 3, Longhua Industrial Zone\nGuangzhou, Guangdong 510000\nPEOPLE'S REPUBLIC OF CHINA", make_value_style()),
         Paragraph("CERTIFICATE OF ORIGIN\n(Combined declaration and certificate)\nFORM A\nIssued in: CHINA", 
                   ParagraphStyle('cert', fontName='Helvetica-Bold', fontSize=10, textColor=colors.HexColor("#1a3a6b")))],
    ]
    tt = Table(top, colWidths=[95*mm, 85*mm])
    tt.setStyle(TableStyle([('BOX', (0,0), (-1,-1), 1, colors.HexColor("#1a3a6b")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#dce8f5")),
        ('PADDING', (0,0), (-1,-1), 5), ('FONTSIZE', (0,0), (-1,-1), 8.5)]))
    elems.append(tt)
    elems.append(Spacer(1, 3*mm))

    mid = [
        [Paragraph("<b>2. Goods consigned to (Consignee's name, address, country)</b>", make_label_style()),
         Paragraph("<b>3. Means of transport and route (as far as known)</b>", make_label_style())],
        [Paragraph("Mumbai Imports Pvt. Ltd.\nPlot 44, JNPT Special Economic Zone\nNavi Mumbai, Maharashtra 400707\nREPUBLIC OF INDIA\nIEC: 3306014789", make_value_style()),
         Paragraph("Departure date: 14 October 2024\nVessel: MV COSCO GUANGZHOU\nPort of loading: Guangzhou, CHINA\nPort of discharge: JNPT Mumbai, INDIA\n\nCountry of destination: INDIA", make_value_style())],
    ]
    mt2 = Table(mid, colWidths=[95*mm, 85*mm])
    mt2.setStyle(TableStyle([('BOX', (0,0), (-1,-1), 1, colors.HexColor("#1a3a6b")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#dce8f5")),
        ('PADDING', (0,0), (-1,-1), 5), ('FONTSIZE', (0,0), (-1,-1), 8.5)]))
    elems.append(mt2)
    elems.append(Spacer(1, 3*mm))

    goods_header = [["4. Item no.", "5. Marks & numbers", "6. Number & kind of packages; description", "7. HS Code", "8. Origin criterion", "9. Gross weight", "10. No. & date of invoices"]]
    goods = [
        ["1", "MIPL/IND/847\nCtns 1–34", "34 Cartons\nNike Air Max 270\nAthletic Footwear\nAssorted Sizes US 6–12\n340 Pairs", "6404.11.90", "P\n(Wholly obtained in China)", "272 kg", "INV-XYZ-2024-0847\n10 Oct 2024"],
    ]
    gt = Table(goods_header + goods, colWidths=[12*mm, 28*mm, 55*mm, 20*mm, 22*mm, 20*mm, 25*mm])
    gt.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1a3a6b")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white), ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 7.5), ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#1a3a6b")),
        ('INNERGRID', (0,0), (-1,-1), 0.3, colors.HexColor("#aaaaaa")),
        ('PADDING', (0,0), (-1,-1), 4), ('VALIGN', (0,0), (-1,-1), 'TOP')]))
    elems.append(gt)
    elems.append(Spacer(1, 5*mm))

    dec = [
        [Paragraph("<b>11. Certification</b>", make_label_style()),
         Paragraph("<b>12. Declaration by the exporter</b>", make_label_style())],
        [Paragraph("It is hereby certified, on the basis of control carried out, that the declaration by the exporter is correct.\n\n"
                   "Guangzhou Entry-Exit Inspection and Quarantine Bureau\nGuangzhou, People's Republic of China\n\n"
                   "Date: 12 October 2024\n\nSignature: ___________________________\nStamp:", make_value_style()),
         Paragraph("The undersigned hereby declares that the above details and statements are correct, that all the goods were produced in:\n\n"
                   "CHINA\n\nand that they comply with the origin requirements specified for these goods in the Generalized System of Preferences for goods exported to India.\n\n"
                   "Guangzhou, China — 10 October 2024\n\nAuthorized Signatory: ___________________________", make_value_style())],
    ]
    dt = Table(dec, colWidths=[95*mm, 85*mm])
    dt.setStyle(TableStyle([('BOX', (0,0), (-1,-1), 1, colors.HexColor("#1a3a6b")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#aaaaaa")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#dce8f5")),
        ('PADDING', (0,0), (-1,-1), 5), ('FONTSIZE', (0,0), (-1,-1), 8.5)]))
    elems.append(dt)
    doc.build(elems)
    print(f"✅ Generated: {path}")
    return path


if __name__ == "__main__":
    print("🚀 VeriTrade Document Generator")
    print("=" * 50)
    gen_invoice_electronics()
    gen_invoice_garments()
    gen_invoice_machinery()
    gen_invoice_pharma()
    gen_canada_customs_siemens()
    gen_canada_customs_lg()
    gen_bill_of_lading()
    gen_packing_list()
    gen_certificate_of_origin()
    print("=" * 50)
    print("✅ All documents generated successfully!")
