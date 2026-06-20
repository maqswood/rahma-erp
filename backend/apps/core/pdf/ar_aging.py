"""Generate a PDF AR Aging report."""
from datetime import date
from reportlab.platypus import Paragraph, Spacer, HRFlowable, Table, TableStyle
from reportlab.lib import colors
from .base import (
    _styles, _header_table, build_pdf,
    BRAND_DARK, ACCENT, LIGHT_GREY, MID_GREY, PAGE_W, MARGIN,
    COMPANY_NAME, COMPANY_ADDRESS, COMPANY_PHONE, ParagraphStyle
)


def _sar(val) -> str:
    return f'SAR {float(val):,.2f}'


def generate_ar_aging_pdf(aging_data: list, as_of: date = None) -> bytes:
    as_of = as_of or date.today()
    s = _styles()
    story = []

    story.append(_header_table(
        left_lines=[
            f'<b>{COMPANY_NAME}</b>',
            COMPANY_ADDRESS,
            COMPANY_PHONE,
        ],
        right_lines=[
            '<b>AR AGING REPORT</b>',
            f'As of: {as_of.strftime("%d %B %Y")}',
            f'Branches: {len(aging_data)}',
        ],
        styles=s,
    ))
    story.append(HRFlowable(width='100%', thickness=2, color=BRAND_DARK, spaceAfter=10))

    # ── Summary totals ────────────────────────────────────────────────────────
    grand_delivered = sum(r['total_delivered'] for r in aging_data)
    grand_collected = sum(r['total_collected'] for r in aging_data)
    grand_balance   = sum(r['net_balance']     for r in aging_data)
    bucket_totals   = {key: sum(r['aging'][key] for r in aging_data)
                       for key in ['current', 'b31_60', 'b61_90', 'b91_plus']}

    summary_style = ParagraphStyle('sv', fontSize=11, fontName='Helvetica-Bold',
                                   textColor=colors.white, alignment=1)
    lbl_style = ParagraphStyle('sl', fontSize=8, fontName='Helvetica',
                                textColor=colors.white, alignment=1)
    summary_data = [[
        Paragraph('Total Delivered', lbl_style),
        Paragraph('Total Collected', lbl_style),
        Paragraph('Net Balance', lbl_style),
    ], [
        Paragraph(_sar(grand_delivered), summary_style),
        Paragraph(_sar(grand_collected), summary_style),
        Paragraph(_sar(grand_balance),   summary_style),
    ]]
    sum_tbl = Table(summary_data, colWidths=['33%', '33%', '34%'])
    sum_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (1,-1), BRAND_DARK),
        ('BACKGROUND',   (2,0), (2,-1), colors.HexColor('#991b1b') if grand_balance > 0 else colors.HexColor('#166534')),
        ('TOPPADDING',   (0,0), (-1,-1), 8),
        ('BOTTOMPADDING',(0,0), (-1,-1), 8),
        ('LINEAFTER',    (0,0), (1,-1), 0.5, colors.white),
    ]))
    story.append(sum_tbl)
    story.append(Spacer(1, 12))

    # ── Aging table ───────────────────────────────────────────────────────────
    story.append(Paragraph('Aging Breakdown by Branch', s['h3']))

    col_widths = [(PAGE_W - 2 * MARGIN) * w
                  for w in [0.06, 0.20, 0.14, 0.14, 0.115, 0.115, 0.115, 0.115]]

    th = ParagraphStyle('th', fontSize=7, fontName='Helvetica-Bold',
                         textColor=colors.white, alignment=1)
    headers_row = [Paragraph(h, th) for h in [
        '#', 'Branch', '0-30 d', '31-60 d', '61-90 d', '91+ d', 'Collected', 'Net Balance'
    ]]

    rows = [headers_row]
    for idx, row in enumerate(aging_data, 1):
        balance   = row['net_balance']
        bal_color = colors.HexColor('#166534') if balance <= 0 else colors.HexColor('#991b1b')
        bal_style = ParagraphStyle('bal', fontSize=8, fontName='Helvetica-Bold',
                                   textColor=bal_color, alignment=2)

        def _p(val, right=False):
            return Paragraph(val, ParagraphStyle('c', fontSize=8,
                             alignment=2 if right else 0))

        rows.append([
            _p(str(idx)),
            _p(f'<b>{row["branch_code"]}</b> {row["branch_name"]}'),
            _p(_sar(row['aging']['current']),   right=True),
            _p(_sar(row['aging']['b31_60']),    right=True),
            _p(_sar(row['aging']['b61_90']),    right=True),
            _p(_sar(row['aging']['b91_plus']),  right=True),
            _p(_sar(row['total_collected']),    right=True),
            Paragraph(_sar(balance), bal_style),
        ])

    # Totals row
    rows.append([
        Paragraph('', s['body']),
        Paragraph('<b>TOTAL</b>', ParagraphStyle('tot', fontSize=8, fontName='Helvetica-Bold')),
        Paragraph(_sar(bucket_totals['current']),  ParagraphStyle('tr', fontSize=8, fontName='Helvetica-Bold', alignment=2)),
        Paragraph(_sar(bucket_totals['b31_60']),   ParagraphStyle('tr', fontSize=8, fontName='Helvetica-Bold', alignment=2)),
        Paragraph(_sar(bucket_totals['b61_90']),   ParagraphStyle('tr', fontSize=8, fontName='Helvetica-Bold', alignment=2)),
        Paragraph(_sar(bucket_totals['b91_plus']), ParagraphStyle('tr', fontSize=8, fontName='Helvetica-Bold', alignment=2)),
        Paragraph(_sar(grand_collected),           ParagraphStyle('tr', fontSize=8, fontName='Helvetica-Bold', alignment=2)),
        Paragraph(_sar(grand_balance),             ParagraphStyle('tr', fontSize=8, fontName='Helvetica-Bold', alignment=2,
                                                                   textColor=colors.HexColor('#991b1b') if grand_balance > 0 else colors.HexColor('#166534'))),
    ])

    tbl = Table(rows, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0,0),  (-1,0),   BRAND_DARK),
        ('BACKGROUND',    (0,-1), (-1,-1),  LIGHT_GREY),
        ('ROWBACKGROUNDS',(0,1),  (-1,-2),  [colors.white, LIGHT_GREY]),
        ('GRID',          (0,0),  (-1,-1),  0.25, colors.HexColor('#e5e7eb')),
        ('FONTSIZE',      (0,0),  (-1,-1),  8),
        ('TOPPADDING',    (0,0),  (-1,-1),  4),
        ('BOTTOMPADDING', (0,0),  (-1,-1),  4),
        ('LEFTPADDING',   (0,0),  (-1,-1),  4),
        ('RIGHTPADDING',  (0,0),  (-1,-1),  4),
        ('LINEABOVE',     (0,-1), (-1,-1),  1, BRAND_DARK),
        ('VALIGN',        (0,0),  (-1,-1),  'MIDDLE'),
    ]))
    story.append(tbl)

    story.append(Spacer(1, 16))
    story.append(HRFlowable(width='100%', thickness=0.5, color=MID_GREY))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        f'Generated by {COMPANY_NAME} ERP  •  As of {as_of}  •  Amounts in SAR',
        ParagraphStyle('footer', fontSize=7, textColor=MID_GREY, alignment=1)
    ))

    return build_pdf(story, filename=f'ar_aging_{as_of}.pdf')
