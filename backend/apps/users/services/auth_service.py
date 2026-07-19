from django.contrib.auth import authenticate
from typing import Dict, Any, Optional
from apps.users.models import User
from apps.authentication.microsoft.oauth import MicrosoftOAuth
from django.core.exceptions import ValidationError

class AuthService:
    """
    Business logic for authentication. No HTTP concepts here.
    """

    @staticmethod
    def register_user(email: str, password: str, username: str) -> User:
        if User.objects.filter(email=email).exists():
            raise ValidationError({"email": "User with this email already exists."})
        if User.objects.filter(username=username).exists():
            raise ValidationError({"username": "User with this username already exists."})
            
        user = User(
            email=email,
            username=username,
            is_sso_user=False
        )
        user.set_password(password)
        user.save()
        return user

    @staticmethod
    def authenticate_user(email: str, password: str) -> Optional[User]:
        # We need the username to authenticate via Django's ModelBackend if we don't write a custom backend.
        # But we can also authenticate directly by checking password on the retrieved user.
        try:
            user = User.objects.get(email=email)
            if user.check_password(password):
                return user
        except User.DoesNotExist:
            return None
        return None

    @staticmethod
    def authenticate_microsoft_user(code: str) -> User:
        """
        Exchanges code with Microsoft, normalizes the payload, and finds/creates the user.
        """
        ms_user_info = MicrosoftOAuth.authenticate(code)
        email = ms_user_info["email"]
        full_name = ms_user_info["full_name"]
        
        # We use email as the username if the user is newly created
        # A more robust system might generate unique usernames
        username = email.split('@')[0]
        
        # Generate a unique username if necessary
        base_username = username
        counter = 1
        while User.objects.filter(username=username).exclude(email=email).exists():
            username = f"{base_username}{counter}"
            counter += 1

        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                "username": username,
                "is_sso_user": True,
            }
        )
        
        # If an existing non-sso user logs in with MS, mark them as SSO user
        if not created and not user.is_sso_user:
            user.is_sso_user = True
            user.save(update_fields=["is_sso_user", "updated_at"])

        return user