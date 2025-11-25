from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from .models import EmailVerificationToken
from .serializers import UserRegistrationSerializer, UserProfileSerializer, LoginSerializer
import uuid


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()

            # Создаем токен подтверждения
            token = str(uuid.uuid4())
            EmailVerificationToken.objects.create(user=user, token=token)

            # Отправляем email подтверждения
            verification_link = f"{request.build_absolute_uri('/api/auth/verify-email/').rstrip('/')}{token}/"

            # HTML шаблон для email
            html_message = render_to_string('users/email_verification.html', {
                'user': user,
                'verification_link': verification_link,
                'site_name': 'Electronics Online',
            })
            plain_message = strip_tags(html_message)

            try:
                send_mail(
                    subject='Подтверждение email - Electronics Online',
                    message=plain_message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    html_message=html_message,
                    fail_silently=False,
                )

                return Response({
                    'message': 'Регистрация успешна. Проверьте ваш email для подтверждения.',
                    'user_id': user.id
                }, status=status.HTTP_201_CREATED)

            except Exception as e:
                user.delete()
                return Response({
                    'error': 'Не удалось отправить письмо подтверждения. Попробуйте позже.'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class EmailVerificationView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, token):
        try:
            verification_token = EmailVerificationToken.objects.get(token=token)
            if verification_token.is_used:
                return Response({
                    'error': 'Токен уже использован. Зарегистрируйтесь заново.'
                }, status=status.HTTP_400_BAD_REQUEST)

            user = verification_token.user
            if user.is_active:
                return Response({
                    'message': 'Email уже подтвержден.'
                }, status=status.HTTP_200_OK)

            user.is_active = True
            user.save()

            verification_token.is_used = True
            verification_token.save()

            refresh = RefreshToken.for_user(user)

            return Response({
                'message': 'Email успешно подтвержден. Добро пожаловать!',
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                },
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                }
            }, status=status.HTTP_200_OK)

        except EmailVerificationToken.DoesNotExist:
            return Response({
                'error': 'Неверный или истекший токен подтверждения.'
            }, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']

            if not user.is_active:
                return Response({
                    'error': 'Учетная запись не активна. Проверьте ваш email для подтверждения.'
                }, status=status.HTTP_400_BAD_REQUEST)

            if not hasattr(user, 'profile') or not user.profile.is_active_employee:
                return Response({
                    'error': 'Доступ запрещен.'
                }, status=status.HTTP_403_FORBIDDEN)

            refresh = RefreshToken.for_user(user)

            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'is_employee': user.profile.is_employee if hasattr(user, 'profile') else False
                }
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile = request.user.profile
        serializer = UserProfileSerializer(profile)
        return Response(serializer.data)

    def put(self, request):
        profile = request.user.profile
        serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh_token")
            if refresh_token:
                from rest_framework_simplejwt.tokens import RefreshToken
                token = RefreshToken(refresh_token)
                token.blacklist()
            return Response({
                'message': 'Успешный выход из системы'
            }, status=status.HTTP_205_RESET_CONTENT)
        except Exception:
            return Response({
                'error': 'Ошибка при выходе из системы'
            }, status=status.HTTP_400_BAD_REQUEST)


class ResendVerificationView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = request.data.get('email')
        if not email:
            return Response({
                'error': 'Email обязателен для отправки повторного письма подтверждения.'
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(email__iexact=email)
            if user.is_active:
                return Response({
                    'message': 'Email уже подтвержден.'
                }, status=status.HTTP_200_OK)

            EmailVerificationToken.objects.filter(user=user).delete()
            token = str(uuid.uuid4())
            EmailVerificationToken.objects.create(user=user, token=token)

            verification_link = f"{request.build_absolute_uri('/api/auth/verify-email/').rstrip('/')}{token}/"

            html_message = render_to_string('users/email_verification.html', {
                'user': user,
                'verification_link': verification_link,
                'site_name': 'Electronics Online',
            })
            plain_message = strip_tags(html_message)

            send_mail(
                subject='Повторное подтверждение email - Electronics Online',
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                html_message=html_message,
                fail_silently=False,
            )

            return Response({
                'message': 'Письмо подтверждения отправлено повторно.'
            }, status=status.HTTP_200_OK)

        except User.DoesNotExist:
            return Response({
                'error': 'Пользователь с таким email не найден.'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'error': 'Не удалось отправить письмо подтверждения.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
