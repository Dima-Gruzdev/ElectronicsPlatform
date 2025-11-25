from django.urls import path
from .views import RegisterView, LoginView, EmailVerificationView, UserProfileView, LogoutView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('verify-email/<str:token>/', EmailVerificationView.as_view(), name='email-verify'),
    path('profile/', UserProfileView.as_view(), name='user-profile'),
]
