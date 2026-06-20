"""
Shared PDF generation utilities using ReportLab.
All PDF generators return a bytes object (the PDF content).
"""
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph,
    Spacer, HRFlowable
)
from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT

# ── Brand colours ──────────────────────────────────────────────────────────────
BRAND_DARK  = colors.HexColor('#1e3a5f')
BRAND_LIGHT = colors.HexColor('#2d5a8e')
ACCENT      = colors.HexColor('#f59e0b')
LIGHT_GREY  = colors.HexColor('#f3f4f6')
MID_GREY    = colors.HexColor('#9ca3af')
TEXT        = colors.HexColor('#111827')

PAGE_W, PAGE_H = A4
MARGIN = 20 * mm


def _styles():
    base = getSampleStyleSheet()
    return {
        'title':    ParagraphStyle('title',    fontSize=18, textColor=BRAND_DARK,  spaceAfter=2,  fontName='Helvetica-Bold'),
        'subtitle': ParagraphStyle('subtitle', fontSize=10, textColor=MID_GREY,    spaceAfter=12, fontName='Helvetica'),
        'h3':       ParagraphStyle('h3',       fontSize=10, textColor=BRAND_DARK,  spaceBefore=10, spaceAfter=4, fontName='Helvetica-Bold'),
        'body':     ParagraphStyle('body',     fontSize=9,  textColor=TEXT,        fontName='Helvetica'),
        'right':    ParagraphStyle('right',    fontSize=9,  textColor=TEXT,        fontName='Helvetica', alignment=TA_RIGHT),
        'total':    ParagraphStyle('total',    fontSize=11, textColor=BRAND_DARK,  fontName='Helvetica-Bold', alignment=TA_RIGHT),
        'label':    ParagraphStyle('label',    fontSize=8,  textColor=MID_GREY,    fontName='Helvetica'),
        'value':    ParagraphStyle('value',    fontSize=9,  textColor=TEXT,        fontName='Helvetica-Bold'),
    }


def _header_table(left_lines: list[str], right_lines: list[str], styles) -> Table:
    """Two-column header: company info left, document meta right."""
    left  = [Paragraph(l, styles['body']) for l in left_lines]
    right = [Paragraph(r, styles['right']) for r in right_lines]
    tbl   = Table([[left, right]], colWidths=['60%', '40%'])
    tbl.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ]))
    return tbl


def _meta_table(pairs: list[tuple[str,str]], styles, cols=2) -> Table:
    """Key-value grid — used for invoice/document metadata."""
    rows = []
    row  = []
    for i, (k, v) in enumerate(pairs):
        cell = [Paragraph(k, styles['label']), Paragraph(v or '—', styles['value'])]
        row.append(cell)
        if len(row) == cols:
            rows.append(row)
            row = []
    if row:
        while len(row) < cols:
            row.append('')
        rows.append(row)

    col_w = (PAGE_W - 2 * MARGIN) / cols
    tbl   = Table(rows, colWidths=[col_w] * cols)
    tbl.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    return tbl


def _line_table(headers: list[str], rows: list[list], col_widths: list,
                styles, currency_cols: set = None) -> Table:
    """Styled line-item table."""
    currency_cols = currency_cols or set()
    header_row = [Paragraph(h, ParagraphStyle('th', fontSize=8, textColor=colors.white,
                                               fontName='Helvetica-Bold', alignment=TA_CENTER))
                  for h in headers]
    data = [header_row]
    for row in rows:
        data.append([Paragraph(str(c), styles['body']) for c in row])

    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    style_cmds = [
        ('BACKGROUND',  (0,0), (-1,0), BRAND_DARK),
        ('TEXTCOLOR',   (0,0), (-1,0), colors.white),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, LIGHT_GREY]),
        ('GRID',        (0,0), (-1,-1), 0.25, colors.HexColor('#e5e7eb')),
        ('FONTSIZE',    (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING',(0,0), (-1,-1), 5),
        ('TOPPADDING',  (0,0), (-1,-1), 4),
        ('BOTTOMPADDING',(0,0),(-1,-1), 4),
        ('VALIGN',      (0,0), (-1,-1), 'MIDDLE'),
    ]
    for col in currency_cols:
        style_cmds.append(('ALIGN', (col,1), (col,-1), 'RIGHT'))
    tbl.setStyle(TableStyle(style_cmds))
    return tbl


def build_pdf(story: list, filename: str = 'document.pdf') -> bytes:
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            leftMargin=MARGIN, rightMargin=MARGIN,
                            topMargin=MARGIN,  bottomMargin=MARGIN,
                            title=filename)
    doc.build(story)
    return buf.getvalue()


COMPANY_NAME    = 'Rahma Trading Co.'
COMPANY_ADDRESS = 'Jeddah, Saudi Arabia'
COMPANY_VAT     = 'VAT: 300000000000003'
COMPANY_PHONE   = '+966 12 000 0000'
