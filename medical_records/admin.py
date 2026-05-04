from django.contrib import admin
from .models import MedicalRecord

@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):
    list_display = ['patient', 'doctor', 'record_date', 'record_type', 'is_confidential', 'created_at']
    list_filter = ['record_type', 'record_date', 'is_confidential']
    search_fields = ['patient__username', 'doctor__username', 'diagnosis']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'record_date'
