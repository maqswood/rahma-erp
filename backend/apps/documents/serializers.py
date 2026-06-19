from rest_framework import serializers
from .models import Document

class DocumentSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()

    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and request:
            return request.build_absolute_uri(obj.file.url)
        return None

    class Meta:
        model = Document
        fields = '__all__'
        read_only_fields = ['id','created_at','updated_at','created_by','updated_by','file_size','content_type']
