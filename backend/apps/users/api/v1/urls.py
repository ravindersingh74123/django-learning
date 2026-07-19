from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.RegisterAPIView.as_view(), name='auth-register'),
    path('login/', views.LoginAPIView.as_view(), name='auth-login'),
    path('microsoft/login/', views.MicrosoftLoginAPIView.as_view(), name='ms-login'),
    path('microsoft/callback/', views.MicrosoftCallbackAPIView.as_view(), name='ms-callback'),
    path('me/', views.MeAPIView.as_view(), name='auth-me'),
    path('logout/', views.LogoutAPIView.as_view(), name='auth-logout'),
]