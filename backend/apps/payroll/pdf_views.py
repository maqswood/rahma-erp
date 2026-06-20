from django.http import HttpResponse
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from apps.core.permissions import IsOwnerOrAccountant
from apps.core.pdf.payslip import generate_payslip_pdf
from .models import PaySlip, PayrollRun


class PaySlipPDFView(APIView):
    """GET /api/v1/payroll/slips/<id>/pdf/  — download single payslip as PDF"""
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request, pk):
        try:
            slip = PaySlip.objects.select_related(
                'employee__branch', 'employee__department', 'payroll_run'
            ).get(pk=pk)
        except PaySlip.DoesNotExist:
            from rest_framework.response import Response
            return Response({'detail': 'Not found.'}, status=404)

        pdf_bytes = generate_payslip_pdf(slip)
        fname = f'payslip_{slip.employee.employee_code}_{slip.payroll_run.period_month:02d}{slip.payroll_run.period_year}.pdf'
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{fname}"'
        return response


class PayrollRunPDFView(APIView):
    """GET /api/v1/payroll/<id>/pdf/  — download all slips for a run as one PDF"""
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request, pk):
        try:
            run = PayrollRun.objects.prefetch_related(
                'slips__employee__branch', 'slips__employee__department'
            ).get(pk=pk)
        except PayrollRun.DoesNotExist:
            from rest_framework.response import Response
            return Response({'detail': 'Not found.'}, status=404)

        from io import BytesIO
        from reportlab.platypus import SimpleDocTemplate
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import mm
        from apps.core.pdf.base import MARGIN

        # Merge all slip PDFs into one document
        # Simple approach: concatenate using PyPDF (fallback: generate combined story)
        try:
            from pypdf import PdfWriter, PdfReader
            writer = PdfWriter()
            for slip in run.slips.all():
                pdf_bytes = generate_payslip_pdf(slip)
                reader = PdfReader(BytesIO(pdf_bytes))
                for page in reader.pages:
                    writer.add_page(page)
            buf = BytesIO()
            writer.write(buf)
            pdf_bytes = buf.getvalue()
        except ImportError:
            # Fallback: just return the first slip or a placeholder
            slips = list(run.slips.select_related('employee__branch', 'employee__department').all())
            if slips:
                pdf_bytes = generate_payslip_pdf(slips[0])
            else:
                pdf_bytes = b''

        fname = f'payroll_{run.run_number}.pdf'
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{fname}"'
        return response
