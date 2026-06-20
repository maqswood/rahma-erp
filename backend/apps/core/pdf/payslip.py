"""Generate a PDF payslip for a single PaySlip instance."""
from reportlab.platypus import Paragraph, Spacer, HRFlowable, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from .base import (
    _styles, _header_table, _meta_table, build_pdf,
    BRAND_DARK, ACCENT, LIGHT_GREY, MID_GREY, PAGE_W, MARGIN, COMPANY_NAME,
    COMPANY_ADDRESS, COMPANY_VAT, COMPANY_PHONE, ParagraphStyle
)


def _sar(val) -> str:
    return f'SAR {float(val):,.2f}'


def _row(label: str, amount, styles, highlight=False) -> list:
    style = ParagraphStyle('row_val', fontSize=9, fontName='Helvetica-Bold' if highlight else 'Helvetica',
                           textColor=BRAND_DARK if highlight else colors.HexColor('#111827'))
    return [Paragraph(label, styles['body']), Paragraph(_sar(amount), style)]


def generate_payslip_pdf(slip) -> bytes:
    """
    slip: PaySlip ORM instance with .employee and .payroll_run pre-fetched.
    """
    s = _styles()
    emp  = slip.employee
    run  = slip.payroll_run
    story = []

    # ── Header ──────────────────────────────────────────────────────────────
    story.append(_header_table(
        left_lines=[
            f'<b>{COMPANY_NAME}</b>',
            COMPANY_ADDRESS,
            COMPANY_VAT,
            COMPANY_PHONE,
        ],
        right_lines=[
            '<b>PAY SLIP</b>',
            f'Period: {run.period_month:02d}/{run.period_year}',
            f'Run: {run.run_number}',
        ],
        styles=s,
    ))
    story.append(HRFlowable(width='100%', thickness=2, color=BRAND_DARK, spaceAfter=10))

    # ── Employee meta ────────────────────────────────────────────────────────
    story.append(Paragraph('Employee Information', s['h3']))
    story.append(_meta_table([
        ('Employee Code', emp.employee_code),
        ('Full Name',     emp.full_name),
        ('Job Title',     emp.job_title),
        ('Department',    emp.department.name if emp.department else ''),
        ('Branch',        emp.branch.name if emp.branch else ''),
        ('National ID',   emp.national_id),
    ], s, cols=2))

    story.append(Spacer(1, 8))
    story.append(HRFlowable(width='100%', thickness=0.5, color=MID_GREY, spaceAfter=8))

    # ── Earnings / Deductions split ──────────────────────────────────────────
    col_w = (PAGE_W - 2 * MARGIN) / 2 - 5

    # Earnings
    earn_data = [
        [Paragraph('Earnings', ParagraphStyle('eh', fontSize=9, fontName='Helvetica-Bold',
                                               textColor=colors.white)),
         Paragraph('Amount', ParagraphStyle('eh2', fontSize=9, fontName='Helvetica-Bold',
                                             textColor=colors.white, alignment=1))],
        *[_row(label, val, s) for label, val in [
            ('Basic Salary',        slip.basic_salary),
            ('Housing Allowance',   slip.housing_allowance),
            ('Transport Allowance', slip.transport_allowance),
            ('Other Allowances',    slip.other_allowances),
            ('Overtime',            slip.overtime_amount),
        ]],
    ]
    earn_tbl = Table(earn_data, colWidths=[col_w * 0.65, col_w * 0.35])
    earn_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,0), BRAND_DARK),
        ('ROWBACKGROUNDS',(0,1),(-1,-1), [colors.white, LIGHT_GREY]),
        ('GRID',         (0,0), (-1,-1), 0.25, colors.HexColor('#e5e7eb')),
        ('FONTSIZE',     (0,0), (-1,-1), 8),
        ('LEFTPADDING',  (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING',   (0,0), (-1,-1), 4),
        ('BOTTOMPADDING',(0,0), (-1,-1), 4),
        ('ALIGN',        (1,1), (1,-1), 'RIGHT'),
    ]))

    # Deductions
    ded_data = [
        [Paragraph('Deductions', ParagraphStyle('dh', fontSize=9, fontName='Helvetica-Bold',
                                                 textColor=colors.white)),
         Paragraph('Amount', ParagraphStyle('dh2', fontSize=9, fontName='Helvetica-Bold',
                                             textColor=colors.white, alignment=1))],
        _row('Total Deductions', slip.deductions, s),
    ]
    ded_tbl = Table(ded_data, colWidths=[col_w * 0.65, col_w * 0.35])
    ded_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,0), colors.HexColor('#991b1b')),
        ('ROWBACKGROUNDS',(0,1),(-1,-1), [colors.white]),
        ('GRID',         (0,0), (-1,-1), 0.25, colors.HexColor('#e5e7eb')),
        ('FONTSIZE',     (0,0), (-1,-1), 8),
        ('LEFTPADDING',  (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING',   (0,0), (-1,-1), 4),
        ('BOTTOMPADDING',(0,0), (-1,-1), 4),
        ('ALIGN',        (1,1), (1,-1), 'RIGHT'),
    ]))

    story.append(Paragraph('Earnings & Deductions', s['h3']))
    side_tbl = Table([[earn_tbl, '', ded_tbl]], colWidths=[col_w, 10, col_w])
    side_tbl.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(side_tbl)

    story.append(Spacer(1, 10))

    # ── Net salary box ───────────────────────────────────────────────────────
    net_style = ParagraphStyle('net', fontSize=14, fontName='Helvetica-Bold',
                                textColor=colors.white, alignment=1)
    net_label = ParagraphStyle('netlbl', fontSize=9, fontName='Helvetica',
                                textColor=colors.white, alignment=1)
    net_tbl = Table([
        [Paragraph('GROSS SALARY', net_label), '', Paragraph('NET SALARY', net_label)],
        [Paragraph(_sar(slip.gross_salary), net_style), '', Paragraph(_sar(slip.net_salary), net_style)],
    ], colWidths=['45%', '10%', '45%'])
    net_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (0,-1), BRAND_DARK),
        ('BACKGROUND',   (2,0), (2,-1), colors.HexColor('#166534')),
        ('TOPPADDING',   (0,0), (-1,-1), 8),
        ('BOTTOMPADDING',(0,0), (-1,-1), 8),
        ('ROUNDEDCORNERS', [4]),
    ]))
    story.append(net_tbl)

    story.append(Spacer(1, 20))
    story.append(HRFlowable(width='100%', thickness=0.5, color=MID_GREY))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        f'Generated by {COMPANY_NAME} ERP • This is a computer-generated document.',
        ParagraphStyle('footer', fontSize=7, textColor=MID_GREY, alignment=1)
    ))

    return build_pdf(story, filename=f'payslip_{emp.employee_code}_{run.period_month:02d}{run.period_year}.pdf')
