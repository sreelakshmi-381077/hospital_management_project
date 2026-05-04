from django.contrib import admin
from .models import UserProfile, DoctorProfile, PatientProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'phone', 'created_at']
    list_filter = ['role', 'created_at']
    search_fields = ['user__username', 'user__email', 'phone']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'specialty', 'license_number', 'experience_years', 'consultation_fee']
    list_filter = ['specialty', 'experience_years', 'created_at']
    search_fields = ['user__username', 'user__email', 'license_number', 'specialty']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'date_of_birth', 'blood_group', 'emergency_contact']
    list_filter = ['blood_group', 'created_at']
    search_fields = ['user__username', 'user__email', 'emergency_contact']
    readonly_fields = ['created_at', 'updated_at']
