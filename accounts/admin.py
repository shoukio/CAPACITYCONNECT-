from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser, Department, EmployeeProfile


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Capacity Connect', {
            'fields': ('role', 'full_name', 'profile_photo', 'department', 'designation', 'phone'),
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Capacity Connect', {
            'classes': ('wide',),
            'fields': ('email', 'full_name', 'role', 'department', 'designation', 'phone'),
        }),
    )
    list_display = UserAdmin.list_display + ('full_name', 'role', 'department')
    list_filter = UserAdmin.list_filter + ('role', 'department')
    search_fields = ('username', 'email', 'full_name')


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    search_fields = ('name',)


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'employee_id', 'location', 'joined_organization')
    search_fields = ('user__username', 'user__full_name', 'employee_id')
    list_filter = ('location',)
