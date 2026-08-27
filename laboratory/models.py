from django.db import models
from django.conf import settings  # 🔄 FIXED: Point to our custom Stage 4 user model
from patients.models import Patient
from doctors.models import Doctor

class LabTest(models.Model):
    CATEGORY_CHOICES = [
        ('Hematology', 'Hematology / Blood Work'),
        ('Biochemistry', 'Biochemistry & Clinical Chemistry'),
        ('Microbiology', 'Microbiology & Cultures'),
        ('Immunology', 'Immunology & Serology'),
        ('Radiology', 'Radiology / X-Ray / CT / MRI'),
        ('Pathology', 'Pathology & Histology'),
        ('Cardiology', 'Cardiology (ECG / Echo)'),
        ('General', 'General Health Panel'),
    ]

    test_code = models.CharField(max_length=20, unique=True, default='LAB-1001')
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='General')
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=300.00)
    sample_type = models.CharField(max_length=100, default='Blood', help_text="e.g. Blood, Urine, Saliva, Swab")
    normal_range = models.CharField(max_length=150, help_text="e.g. 13.5 - 17.5 g/dL, 70 - 99 mg/dL")
    unit = models.CharField(max_length=50, blank=True, null=True, help_text="e.g. mg/dL, g/dL, /uL")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.test_code} - {self.name} (Rs. {self.price})"


class LabReport(models.Model):
    STATUS_CHOICES = [
        ('Requested', 'Test Requested'),
        ('Sample Collected', 'Sample Collected'),
        ('Processing', 'Analyzing / In Lab'),
        ('Completed', 'Completed / Verified'),
        ('Cancelled', 'Cancelled'),
    ]

    report_number = models.CharField(max_length=20, unique=True, default='REP-1001')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='lab_reports')
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True, related_name='ordered_labs')
    test = models.ForeignKey(LabTest, on_delete=models.CASCADE, related_name='reports')
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default='Requested')
    result_value = models.CharField(max_length=150, blank=True, null=True, help_text="Enter measured result value")
    is_normal = models.BooleanField(default=True, help_text="Uncheck if result is abnormal / high risk")
    technician_remarks = models.TextField(blank=True, null=True)
    # 🔄 FIXED: Pointed ForeignKey to settings.AUTH_USER_MODEL to avoid role-access clashes
    performed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='performed_reports')
    sample_collected_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.report_number}: {self.test.name} for {self.patient.name} [{self.status}]"
