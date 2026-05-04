from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Invoice(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('partially-paid', 'Partially Paid'),
        ('overdue', 'Overdue'),
    ]
    
    INVOICE_TYPE_CHOICES = [
        ('consultation', 'Consultation'),
        ('test', 'Lab Test'),
        ('procedure', 'Procedure'),
        ('medication', 'Medication'),
        ('other', 'Other'),
    ]
    
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='invoices')
    invoice_number = models.CharField(max_length=50, unique=True)
    appointment = models.ForeignKey('appointments.Appointment', on_delete=models.SET_NULL, null=True, blank=True)
    invoice_type = models.CharField(max_length=20, choices=INVOICE_TYPE_CHOICES, default='consultation')
    description = models.TextField()
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    test_charges = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    medicine_charges = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    other_charges = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    issue_date = models.DateField(auto_now_add=True)
    due_date = models.DateField()
    payment_date = models.DateField(null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='invoices_created')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.patient}"
    
    def save(self, *args, **kwargs):
        # Only recalculate if individual charges are set, otherwise keep the direct total_amount
        if self.consultation_fee or self.test_charges or self.medicine_charges or self.other_charges:
            self.total_amount = (self.consultation_fee + self.test_charges + 
                                self.medicine_charges + self.other_charges) - self.discount
        super().save(*args, **kwargs)
    
    class Meta:
        ordering = ['-issue_date']
        verbose_name_plural = "Invoices"


class Payment(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Cash'),
        ('card', 'Card'),
        ('cheque', 'Cheque'),
        ('online', 'Online Transfer'),
    ]
    
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    transaction_id = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    payment_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Payment {self.id} - {self.invoice.invoice_number}"
    
    class Meta:
        ordering = ['-payment_date']
        verbose_name_plural = "Payments"
