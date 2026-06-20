from django.http import HttpResponse
from rest_framework.views import APIView
from apps.core.permissions import IsAuthenticated
from apps.core.pdf.delivery_note import generate_delivery_note_pdf
from apps.core.pdf.purchase_order import generate_purchase_order_pdf
from .models import Delivery, Purchase


class DeliveryNotePDFView(APIView):
    """GET /api/v1/operations/deliveries/<id>/pdf/"""
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            delivery = Delivery.objects.select_related(
                'branch', 'request', 'created_by'
            ).prefetch_related('items__product__unit').get(pk=pk)
        except Delivery.DoesNotExist:
            from rest_framework.response import Response
            return Response({'detail': 'Not found.'}, status=404)

        pdf_bytes = generate_delivery_note_pdf(delivery)
        fname = f'delivery_{delivery.delivery_number}.pdf'
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{fname}"'
        return response


class PurchaseOrderPDFView(APIView):
    """GET /api/v1/operations/purchases/<id>/pdf/"""
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            purchase = Purchase.objects.select_related(
                'supplier', 'created_by'
            ).prefetch_related('items__product__unit').get(pk=pk)
        except Purchase.DoesNotExist:
            from rest_framework.response import Response
            return Response({'detail': 'Not found.'}, status=404)

        pdf_bytes = generate_purchase_order_pdf(purchase)
        fname = f'po_{purchase.purchase_number}.pdf'
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{fname}"'
        return response
