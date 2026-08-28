from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (('Reflex', {'fields': ('role','phone')}),)
    list_display = ('username','first_name','last_name','role','phone','is_active')
    list_filter = ('role','is_active')
