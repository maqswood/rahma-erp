from rest_framework.permissions import BasePermission

ROLE_OWNER = 'owner'
ROLE_ACCOUNTANT = 'accountant'
ROLE_SALES_VAN_MANAGER = 'sales_van_manager'
ROLE_SALES_VAN_STAFF = 'sales_van_staff'
ROLE_BRANCH_MANAGER = 'branch_manager'
ROLE_CASH_COLLECTOR = 'cash_collector'
ROLE_AUDITOR = 'auditor'


class IsOwner(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and request.user.role == ROLE_OWNER)


class IsOwnerOrAccountant(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and request.user.role in (ROLE_OWNER, ROLE_ACCOUNTANT))


class IsSalesVan(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and request.user.role in (ROLE_OWNER, ROLE_SALES_VAN_MANAGER, ROLE_SALES_VAN_STAFF))


class IsBranchManager(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and request.user.role in (ROLE_OWNER, ROLE_BRANCH_MANAGER))


class IsCashCollector(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and request.user.role in (ROLE_OWNER, ROLE_ACCOUNTANT, ROLE_CASH_COLLECTOR))


class BranchAccessMixin:
    """
    Mixin for views that must restrict branch managers to their own branch.
    Use in get_queryset: filter by request.user.branch if role == branch_manager.
    """
    def get_branch_filter(self, request):
        user = request.user
        if user.role == ROLE_BRANCH_MANAGER and user.branch:
            return {'branch': user.branch}
        return {}
