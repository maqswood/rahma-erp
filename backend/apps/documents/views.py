from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import Document
from .serializers import DocumentSerializer

class DocumentListCreateView(generics.ListCreateAPIView):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['reference_type','reference_id']

    def perform_create(self, serializer):
        file = self.request.FILES.get('file')
        kwargs = {'created_by': self.request.user}
        if file:
            kwargs['file_size'] = file.size
            kwargs['content_type'] = file.content_type
        serializer.save(**kwargs)

class DocumentDetailView(generics.RetrieveDestroyAPIView):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated]
