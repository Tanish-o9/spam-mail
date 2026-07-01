from django.urls import path
from .views import RegisterView, LoginView, SendOTPView, VerifyOTPView, GoogleLoginView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='auth_register'),
    path('login/', LoginView.as_view(), name='auth_login'),
    path('send-otp/', SendOTPView.as_view(), name='auth_send_otp'),
    path('verify-otp/', VerifyOTPView.as_view(), name='auth_verify_otp'),
    path('google/', GoogleLoginView.as_view(), name='auth_google'),
]
