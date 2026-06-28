"""
Celery tasks for email notifications.
All emails are fire-and-forget — failures are logged, never raised.
"""
from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


def _send(subject, body, recipients):
    if not recipients:
        return
    try:
        send_mail(
            subject=f'[Rahma ERP] {subject}',
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipients,
            fail_silently=False,
        )
    except Exception as exc:
        logger.error('Email failed: %s — %s', subject, exc)


@shared_task(name='notify_document_advanced')
def notify_document_advanced(doc_type: str, doc_number: str, new_status: str, advanced_by: str):
    """Notify owner + accountant when any document advances status."""
    from apps.users.models import User
    recipients = list(
        User.objects.filter(role__in=['owner', 'accountant'], is_active=True)
        .values_list('email', flat=True)
    )
    recipients = [e for e in recipients if e]
    subject = f'{doc_type} {doc_number} → {new_status}'
    body = (
        f'{doc_type} {doc_number} has been advanced to "{new_status}" by {advanced_by}.\n\n'
        f'Log in to Rahma ERP to review and take action.\n'
    )
    _send(subject, body, recipients)


@shared_task(name='notify_low_stock')
def notify_low_stock(product_name: str, product_code: str, current_stock: float, minimum_stock: float):
    """Alert owner when inventory drops below minimum."""
    from apps.users.models import User
    recipients = list(
        User.objects.filter(role='owner', is_active=True).values_list('email', flat=True)
    )
    recipients = [e for e in recipients if e]
    subject = f'Low stock alert — {product_name}'
    body = (
        f'Product: {product_name} ({product_code})\n'
        f'Current stock: {current_stock}\n'
        f'Minimum stock: {minimum_stock}\n\n'
        f'Please arrange a purchase order to replenish stock.\n'
    )
    _send(subject, body, recipients)


@shared_task(name='notify_payroll_ready')
def notify_payroll_ready(run_number: str, period: str, total_amount: float, slip_count: int):
    """Notify owner when payroll run is approved and ready for payment."""
    from apps.users.models import User
    recipients = list(
        User.objects.filter(role='owner', is_active=True).values_list('email', flat=True)
    )
    recipients = [e for e in recipients if e]
    subject = f'Payroll {run_number} ready for payment'
    body = (
        f'Payroll run {run_number} for {period} has been approved.\n\n'
        f'  Employees: {slip_count}\n'
        f'  Total amount: SAR {total_amount:,.2f}\n\n'
        f'Log in to Rahma ERP to mark as paid.\n'
    )
    _send(subject, body, recipients)


@shared_task(name='send_password_reset_email')
def send_password_reset_email(email: str, reset_url: str, username: str):
    """Send password reset link."""
    subject = 'Password reset request'
    body = (
        f'Hello {username},\n\n'
        f'Click the link below to reset your Rahma ERP password:\n\n'
        f'{reset_url}\n\n'
        f'This link expires in 24 hours.\n'
        f'If you did not request a password reset, ignore this email.\n'
    )
    _send(subject, body, [email])
