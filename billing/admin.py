from django.contrib import admin
from .models import Invoice, Payment

@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'patient', 'total_amount', 'paid_amount', 'payment_status', 'issue_date', 'due_date']
    list_filter = ['payment_status', 'invoice_type', 'issue_date']
    search_fields = ['invoice_number', 'patient__username', 'description']
    readonly_fields = ['created_at', 'updated_at', 'total_amount']
    date_hierarchy = 'issue_date'

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['invoice', 'amount', 'payment_method', 'transaction_id', 'payment_date']
    list_filter = ['payment_method', 'payment_date']
    search_fields = ['invoice__invoice_number', 'transaction_id']
    readonly_fields = ['payment_date']
