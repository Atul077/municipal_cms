from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'role', 'ward_number', 'is_verified', 'date_joined']
    list_filter = ['role', 'is_verified', 'is_active']
    search_fields = ['username', 'email', 'phone', 'ward_number']
    fieldsets = UserAdmin.fieldsets + (
        ('Municipal Info', {'fields': ('role', 'phone', 'ward_number', 'address', 'is_verified', 'profile_photo')}),
    )
