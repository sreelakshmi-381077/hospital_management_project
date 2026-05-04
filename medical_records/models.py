from django.db import models
from django.contrib.auth.models import User

class MedicalRecord(models.Model):
    RECORD_TYPE_CHOICES = [
        ('lab-report', 'Lab Report'),
        ('x-ray', 'X-Ray'),
        ('mri-scan', 'MRI Scan'),
        ('ct-scan', 'CT Scan'),
        ('blood-test', 'Blood Test'),
        ('consultation-notes', 'Consultation Notes'),
        ('prescription', 'Prescription'),
        ('discharge-summary', 'Discharge Summary'),
    ]
    
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='medical_records')
    doctor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='medical_records_created')
    record_date = models.DateField()
    record_type = models.CharField(max_length=30, choices=RECORD_TYPE_CHOICES)
    diagnosis = models.TextField()
    treatment = models.TextField()
    prescription = models.TextField(blank=True)
    test_results = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    is_confidential = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.patient} - {self.get_record_type_display()} ({self.record_date})"
    
    class Meta:
        ordering = ['-record_date']
        verbose_name_plural = "Medical Records"
