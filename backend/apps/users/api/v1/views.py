from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import login, logout
from django.conf import settings
from django.shortcuts import redirect
import secrets

from apps.users.api.v1.serializers import RegisterSerializer, LoginSerializer, UserSerializer
from apps.users.services.auth_service import AuthService
from apps.authentication.microsoft.oauth import MicrosoftOAuth
from core.responses import success_response, error_response


class RegisterAPIView(APIView):
    authentication_classes = [] # Public endpoint
    
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = AuthService.register_user(
            email=serializer.validated_data['email'],
            password=serializer.validated_data['password'],
            username=serializer.validated_data['username']
        )
        return Response(success_response(UserSerializer(user).data, "User registered successfully"), status=status.HTTP_201_CREATED)


class LoginAPIView(APIView):
    authentication_classes = [] # Public endpoint
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = AuthService.authenticate_user(
            email=serializer.validated_data['email'],
            password=serializer.validated_data['password']
        )
        
        if not user:
            return Response(error_response({"detail": "Invalid credentials"}), status=status.HTTP_401_UNAUTHORIZED)
            
        login(request, user)
        return Response(success_response(UserSerializer(user).data, "Login successful"))


class MicrosoftLoginAPIView(APIView):
    authentication_classes = [] # Public endpoint
    
    def get(self, request):
        state = secrets.token_urlsafe(32)
        request.session["oauth_state"] = state
        auth_url = MicrosoftOAuth.get_login_url(state)
        # Assuming frontend wants to redirect or open popup
        return Response(success_response({"auth_url": auth_url}))


class MicrosoftCallbackAPIView(APIView):
    authentication_classes = [] # Public endpoint
    
    def get(self, request):
        state = request.GET.get("state")
        expected_state = request.session.pop("oauth_state", None)
        
        if not state or state != expected_state:
            return Response(error_response({"detail": "Invalid OAuth state"}), status=status.HTTP_400_BAD_REQUEST)

        code = request.GET.get("code")
        if not code:
            return Response(error_response({"detail": "No authorization code provided"}), status=status.HTTP_400_BAD_REQUEST)
            
        try:
            user = AuthService.authenticate_microsoft_user(code)
            login(request, user)
            
            # Redirect to frontend
            return redirect(settings.FRONTEND_URL)
        except Exception as e:
            return Response(error_response({"detail": str(e)}), status=status.HTTP_400_BAD_REQUEST)


class MeAPIView(APIView):
    # Requires authentication via session
    
    def get(self, request):
        if not request.user.is_authenticated:
            return Response(error_response({"detail": "Not authenticated"}), status=status.HTTP_401_UNAUTHORIZED)
        return Response(success_response(UserSerializer(request.user).data))


class LogoutAPIView(APIView):
    # Requires authentication
    
    def post(self, request):
        logout(request)
        return Response(success_response(None, "Logged out successfully"))