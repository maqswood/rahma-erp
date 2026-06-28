"""
Password reset via email — token-based, 24h expiry.
Uses Django's built-in PasswordResetTokenGenerator.
"""
import uuid
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status, serializers
from .models import User


class RequestPasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()


class ConfirmPasswordResetSerializer(serializers.Serializer):
    uid   = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(min_length=8)


class RequestPasswordResetView(APIView):
    """POST /api/v1/auth/password-reset/ — send reset email."""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RequestPasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email']

        try:
            user = User.objects.get(email=email, is_active=True)
        except User.DoesNotExist:
            # Don't reveal whether email exists
            return Response({'detail': 'If this email is registered, a reset link has been sent.'})

        token_gen = PasswordResetTokenGenerator()
        token     = token_gen.make_token(user)
        uid       = urlsafe_base64_encode(force_bytes(user.pk))
        reset_url = f"{settings.FRONTEND_URL}/reset-password/{uid}/{token}/"

        try:
            from apps.core.tasks.email import send_password_reset_email
            send_password_reset_email.delay(email, reset_url, user.username)
        except Exception:
            # Celery not running — send synchronously
            from django.core.mail import send_mail
            send_mail(
                subject='[Rahma ERP] Password reset',
                message=f'Reset link: {reset_url}\n\nExpires in 24 hours.',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=True,
            )

        return Response({'detail': 'If this email is registered, a reset link has been sent.'})


class ConfirmPasswordResetView(APIView):
    """POST /api/v1/auth/password-reset/confirm/ — set new password."""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ConfirmPasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            uid  = force_str(urlsafe_base64_decode(serializer.validated_data['uid']))
            user = User.objects.get(pk=uid)
        except (User.DoesNotExist, ValueError, TypeError):
            return Response({'detail': 'Invalid reset link.'}, status=status.HTTP_400_BAD_REQUEST)

        token_gen = PasswordResetTokenGenerator()
        if not token_gen.check_token(user, serializer.validated_data['token']):
            return Response({'detail': 'Reset link has expired or is invalid.'}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(serializer.validated_data['new_password'])
        user.save()
        return Response({'detail': 'Password reset successful. You can now log in.'})
