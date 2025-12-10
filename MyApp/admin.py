from django.contrib import admin
from .models import User, Role, AccessRule



@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'patronymic', 'email', 'is_active', 'created_at', 'updated_at', 'deleted_at']
    search_fields = ['first_name', 'last_name', 'patronymic', 'email']
    list_filter = ['last_name', 'created_at', 'updated_at', 'deleted_at']


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']


@admin.register(AccessRule)
class AccessRuleAdmin(admin.ModelAdmin):
    list_display = ['role', 'action', 'resource', 'allowed']
    search_fields = ['role', 'action']
