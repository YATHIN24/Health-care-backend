# urls.py
from django.urls import path
from .views import SignupAPIView, LoginAPIView, AdminLoginAPIView



urlpatterns = [
    path('api/signup/', SignupAPIView.as_view(), name='signup'),
    path('api/login/', LoginAPIView.as_view(), name='login'),
    path('api/admin-login/', AdminLoginAPIView.as_view(), name='admin-login'),
]
