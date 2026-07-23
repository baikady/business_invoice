"""
Invoice PDF Generator Module
Generates professional PDF invoices for Netherlands-based companies
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from datetime import datetime, timedelta
import os

from config import COMPANY_INFO, CURRENCY_SYMBOL, PAYMENT_TERMS_DAYS, PDF_OUTPUT_DIR, INDIA_BANK_INFO, CURRENCIES


def generate_payment_reference(invoice_number: str) -> str:
    """
    Generate a unique payment reference number.
    Format: INV-YYYYMMDD-XXXXX
    """
    return invoice_number


def create_invoice_pdf(
    invoice_number: str,
    invoice_date: datetime,
    customer_name: str,
    customer_address: str,
    customer_postal_code: str,
    customer_city: str,
    customer_country: str,
    customer_btw_number: str,
    services: list,  # List of dicts: [{description, quantity, unit_price, btw_rate, discount}]
    notes: str = "",
    currency: str = "EUR",          # "EUR" or "INR"
) -> str:
    """
    Generate a professional PDF invoice.
    
    Returns the path to the generated PDF file.
    """
    
    # Create output directory if it doesn't exist
    if not os.path.exists(PDF_OUTPUT_DIR):
        os.makedirs(PDF_OUTPUT_DIR)
    
    # Generate filename
    filename = f"{invoice_number}.pdf"
    filepath = os.path.join(PDF_OUTPUT_DIR, filename)
    
    # Create the PDF document
    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        textColor=colors.HexColor('#2C3E50'),
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        spaceAfter=12,
        textColor=colors.HexColor('#2C3E50'),
        fontName='Helvetica-Bold'
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=6,
        fontName='Helvetica'
    )
    
    small_style = ParagraphStyle(
        'CustomSmall',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.HexColor('#7F8C8D'),
        fontName='Helvetica'
    )
    
    # Build the content
    content = []

    # Company name style for header
    company_name_style = ParagraphStyle(
        'CompanyName',
        parent=styles['Normal'],
        fontSize=16,
        textColor=colors.HexColor('#2C3E50'),
        fontName='Helvetica-Bold',
        spaceAfter=4,
    )

    # Logo path (same directory as this script)
    logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logo.png')

    # Build left cell: logo + company name + address
    left_cell_content = []
    if os.path.exists(logo_path):
        logo_img = Image(logo_path, width=2.5*cm, height=2.5*cm)
        logo_img.hAlign = 'LEFT'
        left_cell_content.append(logo_img)
    left_cell_content.append(Paragraph("Streamli Studio", company_name_style))
    left_cell_content.append(
        Paragraph(
            f"{COMPANY_INFO['address']}<br/>"
            f"{COMPANY_INFO['postal_code']} {COMPANY_INFO['city']}<br/>"
            f"{COMPANY_INFO['country']}<br/><br/>"
            f"Tel: {COMPANY_INFO['phone']}<br/>"
            f"Email: {COMPANY_INFO['email']}",
            normal_style,
        )
    )

    from reportlab.platypus import KeepInFrame
    left_cell = KeepInFrame(10*cm, 6*cm, left_cell_content, hAlign='LEFT')

    header_data = [
        [
            left_cell,
            Paragraph("<b>FACTUUR</b><br/><font size='10'>INVOICE</font>", title_style),
        ]
    ]

    header_table = Table(header_data, colWidths=[10*cm, 7*cm])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
    ]))
    content.append(header_table)
    content.append(Spacer(1, 1*cm))
    
    # Invoice details and customer info side by side
    payment_reference = generate_payment_reference(invoice_number)
    due_date = invoice_date + timedelta(days=PAYMENT_TERMS_DAYS)
    
    invoice_details = Paragraph(
        f"<b>Factuurnummer / Invoice #:</b> {invoice_number}<br/>"
        f"<b>Factuurdatum / Date:</b> {invoice_date.strftime('%d-%m-%Y')}<br/>"
        f"<b>Vervaldatum / Due Date:</b> {due_date.strftime('%d-%m-%Y')}<br/>"
        f"<b>Betalingsreferentie / Payment Ref:</b> {payment_reference}",
        normal_style
    )
    
    customer_info = Paragraph(
        f"<b>Factuur aan / Bill to:</b><br/>"
        f"{customer_name}<br/>"
        f"{customer_address}<br/>"
        f"{customer_postal_code} {customer_city}<br/>"
        f"{customer_country}<br/>"
        f"{f'BTW-nummer: {customer_btw_number}' if customer_btw_number else ''}",
        normal_style
    )
    
    details_table = Table([[invoice_details, customer_info]], colWidths=[8.5*cm, 8.5*cm])
    details_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8F9FA')),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#DEE2E6')),
        ('PADDING', (0, 0), (-1, -1), 10),
    ]))
    content.append(details_table)
    content.append(Spacer(1, 1*cm))
    
    # Services table
    # Determine if any service has a discount
    currency_sym = CURRENCIES.get(currency, CURRENCIES["EUR"])["pdf_symbol"]
    has_discount = any(s.get('discount', 0) > 0 for s in services)

    # Two-line header style: Dutch bold on line 1, English smaller on line 2
    header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontSize=9,
        fontName='Helvetica-Bold',
        textColor=colors.white,
        alignment=1,  # CENTER
        leading=13,
    )

    def hdr(dutch, english):
        return Paragraph(f"{dutch}<br/><font size='7'>{english}</font>", header_style)

    # Always 5 columns — discount is never a column, only appears in the totals summary
    table_header = [
        hdr('Omschrijving', 'Description'),
        hdr('Aantal', 'Qty'),
        hdr(f'Prijs ({currency_sym})', f'Price ({currency_sym})'),
        hdr('BTW', 'VAT %'),
        hdr(f'Totaal ({currency_sym})', f'Total ({currency_sym})'),
    ]
    col_widths = [7*cm, 2*cm, 3*cm, 2*cm, 3*cm]

    table_data = [table_header]
    gross_subtotal = 0
    total_btw = 0
    total_discount = 0

    for service in services:
        gross = service['quantity'] * service['unit_price']
        discount_amt = service.get('discount', 0)
        line_total = gross - discount_amt
        btw_amount = line_total * (service['btw_rate'] / 100)
        gross_subtotal += gross
        total_btw += btw_amount
        total_discount += discount_amt

        # Append discount note to description only for this specific line
        if discount_amt > 0:
            desc = Paragraph(
                f"{service['description']}<br/>"
                f"<font size='8' color='#E74C3C'>"
                f"Korting / Discount: - {currency_sym}{discount_amt:.2f}"
                f"</font>",
                normal_style,
            )
        else:
            desc = Paragraph(service['description'], normal_style)

        table_data.append([
            desc,
            str(service['quantity']),
            f"{service['unit_price']:.2f}",
            f"{service['btw_rate']:.0f}%",
            f"{gross:.2f}",   # always show gross; discount is noted in description
        ])

    net_subtotal = gross_subtotal - total_discount

    # Totals rows: show Korting row only when there is a discount
    # The last (Total) row uses a full-width blue background via SPAN across all columns.
    # Columns 0..(label_col-1) are merged into the label cell for that row.
    label_col = 3  # always column index 3 (5-col layout)

    total_label_style = ParagraphStyle(
        'TotalLabel',
        parent=styles['Normal'],
        fontSize=12,
        fontName='Helvetica-Bold',
        textColor=colors.white,
        alignment=2,  # RIGHT
    )
    total_value_style = ParagraphStyle(
        'TotalValue',
        parent=styles['Normal'],
        fontSize=12,
        fontName='Helvetica-Bold',
        textColor=colors.white,
        alignment=2,  # RIGHT
    )

    if has_discount:
        table_data.append(['', '', '', 'Subtotaal:', f"{currency_sym} {gross_subtotal:.2f}"])
        table_data.append(['', '', '', 'Korting / Discount:', f"- {currency_sym} {total_discount:.2f}"])
        table_data.append(['', '', '', 'BTW/VAT:', f"{currency_sym} {total_btw:.2f}"])
        table_data.append([
            '', '', '',
            Paragraph('Totaal / Total:', total_label_style),
            Paragraph(f"{currency_sym} {net_subtotal + total_btw:.2f}", total_value_style),
        ])
        n_totals = 4
    else:
        table_data.append(['', '', '', 'Subtotaal:', f"{currency_sym} {net_subtotal:.2f}"])
        table_data.append(['', '', '', 'BTW/VAT:', f"{currency_sym} {total_btw:.2f}"])
        table_data.append([
            '', '', '',
            Paragraph('Totaal / Total:', total_label_style),
            Paragraph(f"{currency_sym} {net_subtotal + total_btw:.2f}", total_value_style),
        ])
        n_totals = 3

    services_table = Table(table_data, colWidths=col_widths)
    services_table.setStyle(TableStyle([
        # Header styling
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C3E50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 8),

        # Body styling
        ('FONTSIZE', (0, 1), (-1, -(n_totals + 1)), 10),
        ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
        ('ALIGN', (0, 1), (0, -1), 'LEFT'),

        # Alternating row colors (data rows only)
        ('ROWBACKGROUNDS', (0, 1), (-1, -(n_totals + 1)), [colors.white, colors.HexColor('#F8F9FA')]),

        # Grid for data rows only
        ('GRID', (0, 0), (-1, -(n_totals + 1)), 0.5, colors.HexColor('#DEE2E6')),

        # Totals styling
        ('FONTNAME', (label_col, -n_totals), (-1, -1), 'Helvetica-Bold'),
        ('LINEABOVE', (label_col, -n_totals), (-1, -n_totals), 1, colors.HexColor('#2C3E50')),
        # Full-width blue background + white text for the Total row
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#2C3E50')),
        ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
        # Span the empty left cells into the label cell on the last row
        ('SPAN', (0, -1), (label_col, -1)),
        # Give the total row a bit more height
        ('MINROWHEIGHT', (0, -1), (-1, -1), 28),
    ]))
    content.append(services_table)
    content.append(Spacer(1, 1*cm))
    
    # Payment information
    content.append(Paragraph("<b>Betalingsgegevens / Payment Details:</b>", heading_style))

    if currency == "INR":
        payment_info = Paragraph(
            f"Bank: {INDIA_BANK_INFO.get('bank_name', '')}<br/>"
            f"Account Name: {INDIA_BANK_INFO.get('account_name', '')}<br/>"
            f"Account Number: {INDIA_BANK_INFO.get('account_number', '')}<br/>"
            f"IFSC Code: {INDIA_BANK_INFO.get('ifsc_code', '')}<br/>"
            f"Branch: {INDIA_BANK_INFO.get('branch', '')}<br/>"
            + (f"UPI: {INDIA_BANK_INFO['upi_id']}<br/>" if INDIA_BANK_INFO.get('upi_id') else "")
            + f"<b>Payment Reference: {payment_reference}</b><br/><br/>"
            f"Please include the invoice number with your payment.",
            normal_style
        )
    else:
        payment_info = Paragraph(
            f"Bank: {COMPANY_INFO.get('bank_name', 'N26')}<br/>"
            f"Account Name: {COMPANY_INFO.get('account_name', '')}<br/>"
            f"IBAN: {COMPANY_INFO['iban']}<br/>"
            f"BIC/SWIFT: {COMPANY_INFO['bic']}<br/>"
            f"<b>Betalingsreferentie / Payment Reference: {payment_reference}</b><br/><br/>"
            f"Gelieve het factuurnummer te vermelden bij betaling.<br/>"
            f"<i>Please include the invoice number with your payment.</i>",
            normal_style
        )
    content.append(payment_info)
    content.append(Spacer(1, 0.5*cm))
    
    # Notes
    if notes:
        content.append(Paragraph("<b>Opmerkingen / Notes:</b>", heading_style))
        content.append(Paragraph(notes, normal_style))
        content.append(Spacer(1, 0.5*cm))
    
    # Footer with company details
    content.append(Spacer(1, 1*cm))
    footer_text = Paragraph(
        f"<b>{COMPANY_INFO['name']}</b> | "
        f"KVK: {COMPANY_INFO['kvk_number']} | "
        f"BTW: {COMPANY_INFO['btw_number']} | "
        f"IBAN: {COMPANY_INFO['iban']}",
        small_style
    )
    content.append(footer_text)
    
    # Build the PDF
    doc.build(content)
    
    return filepath


def get_invoice_totals(services: list) -> dict:
    """
    Calculate invoice totals from services list.
    Each service may optionally have a 'discount' key (absolute amount, default 0).
    """
    subtotal = 0
    total_btw = 0
    total_discount = 0

    for service in services:
        gross = service['quantity'] * service['unit_price']
        discount_amt = service.get('discount', 0)
        line_total = gross - discount_amt
        btw_amount = line_total * (service['btw_rate'] / 100)
        subtotal += line_total
        total_btw += btw_amount
        total_discount += discount_amt

    return {
        'subtotal': subtotal,
        'btw': total_btw,
        'total': subtotal + total_btw,
        'discount': total_discount,
    }
