from .models import ActivityLog


def log_activity(request, module, action, object_id='', old_value=None, new_value=None):
    """Record an audit trail entry."""
    ip = request.META.get('HTTP_X_FORWARDED_FOR', request.META.get('REMOTE_ADDR', ''))
    if ',' in ip:
        ip = ip.split(',')[0].strip()
    ActivityLog.objects.create(
        user=request.user if request.user.is_authenticated else None,
        module=module,
        action=action,
        object_id=str(object_id),
        old_value=old_value,
        new_value=new_value,
        ip_address=ip or None,
    )


def get_client_ip(request):
    ip = request.META.get('HTTP_X_FORWARDED_FOR', request.META.get('REMOTE_ADDR', ''))
    return ip.split(',')[0].strip() if ',' in ip else ip
