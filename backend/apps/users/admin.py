from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'username', 'is_sso_user', 'is_active', 'is_staff')
    search_fields = ('email', 'username')
    list_filter = ('is_sso_user', 'is_active', 'is_staff', 'is_superuser')
    
    # Add custom fields to fieldsets if needed
    fieldsets = list(UserAdmin.fieldsets or []) + [
        ('SSO Info', {'fields': ('is_sso_user',)}),
    ]
