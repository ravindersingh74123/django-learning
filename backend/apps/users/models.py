from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    # 'id', 'username', 'password', 'is_active', 'is_staff', 'is_superuser' are inherited from AbstractUser
    email = models.EmailField(unique=True)
    is_sso_user = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email
