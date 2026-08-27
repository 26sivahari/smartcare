from django.db import models
from django.utils import timezone
from patients.models import Patient
from doctors.models import Doctor

class Bed(models.Model):
    BED_TYPES = [
        ('ICU', 'Intensive Care Unit (ICU)'),
        ('General', 'General Ward'),
        ('Emergency', 'Emergency / Trauma'),
        ('Private', 'Private Deluxe Suite'),
        ('Semi-private', 'Semi-Private Room'),
        ('CCU', 'Coronary Care Unit (CCU)'),
    ]
    STATUS_CHOICES = [
        ('Available', 'Available / Vacant'),
        ('Occupied', 'Occupied'),
        ('Maintenance', 'Under Maintenance / Sanitization'),
    ]

    bed_number = models.CharField(max_length=30, unique=True, help_text="e.g. ICU-01, GEN-104, PVT-202")
    bed_type = models.CharField(max_length=30, choices=BED_TYPES, default='General')
    ward = models.CharField(max_length=100, default='Main Ward')
    floor = models.CharField(max_length=50, default='Ground Floor')
    daily_charge = models.DecimalField(max_digits=10, decimal_places=2, default=1000.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Available')
    description = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['bed_number']

    def __str__(self):
        return f"{self.bed_number} ({self.bed_type}) - {self.status}"


class Admission(models.Model):
    STATUS_CHOICES = [
        ('Admitted', 'Currently Admitted'),
        ('Discharged', 'Discharged'),
    ]

    admission_number = models.CharField(max_length=20, unique=True, default='ADM-1001')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='admissions')
    bed = models.ForeignKey(Bed, on_delete=models.CASCADE, related_name='admissions')
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True, related_name='admitted_patients')
    admission_date = models.DateTimeField(default=timezone.now)
    discharge_date = models.DateTimeField(blank=True, null=True)
    reason = models.TextField(help_text="Primary reason for inpatient admission")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Admitted')
    discharge_summary = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-admission_date']

    def __str__(self):
        return f"{self.admission_number}: {self.patient.name} in {self.bed.bed_number} [{self.status}]"

    @property
    def total_days(self):
        end = self.discharge_date if self.discharge_date else timezone.now()
        delta = end - self.admission_date
        days = delta.days
        return max(1, days if delta.seconds > 0 else 1)

    @property
    def estimated_bed_cost(self):
        return float(self.bed.daily_charge) * self.total_days
