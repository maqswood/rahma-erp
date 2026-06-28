from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from apps.core.permissions import IsOwner
from .models import ActivityLog
from .serializers import ActivityLogSerializer


class ActivityLogListView(generics.ListAPIView):
    queryset = ActivityLog.objects.select_related("user").all()
    serializer_class = ActivityLogSerializer
    permission_classes = [IsOwner]
    filterset_fields = ["module", "action", "user"]
    search_fields = ["module", "action", "object_id"]
    ordering_fields = ["created_at"]
    ordering = ["-created_at"]
