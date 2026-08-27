from django.db import models
from django.utils import timezone
from patients.models import Patient
from doctors.models import Doctor
from appointments.models import Appointment

class Medicine(models.Model):
    CATEGORY_CHOICES = [
        ('Antibiotic', 'Antibiotic'),
        ('Analgesic', 'Pain Reliever / Analgesic'),
        ('Antipyretic', 'Fever Reducer / Antipyretic'),
        ('Cardiovascular', 'Cardiovascular / Blood Pressure'),
        ('Antidiabetic', 'Antidiabetic'),
        ('Antihistamine', 'Antihistamine / Allergy'),
        ('Antacid', 'Antacid / Gastrointestinal'),
        ('Vitamin', 'Vitamin & Supplements'),
        ('Respiratory', 'Respiratory / Inhaler'),
        ('Other', 'Other'),
    ]

    medicine_code = models.CharField(max_length=20, unique=True, default='MED-1001')
    name = models.CharField(max_length=150)
    generic_name = models.CharField(max_length=150, blank=True, null=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='Other')
    batch_number = models.CharField(max_length=50)
    quantity = models.IntegerField(default=0, help_text="Current stock units available")
    reorder_level = models.IntegerField(default=20, help_text="Alert threshold when stock drops below this")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=10.00)
    expiry_date = models.DateField()
    manufacturer = models.CharField(max_length=150, default="SmartCare Pharma")
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.batch_number}) - Stock: {self.quantity}"

    @property
    def is_low_stock(self):
        return self.quantity <= self.reorder_level

    @property
    def is_expired(self):
        return self.expiry_date < timezone.now().date()


class Prescription(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending Dispensation'),
        ('Dispensed', 'Dispensed'),
        ('Cancelled', 'Cancelled'),
    ]

    prescription_number = models.CharField(max_length=20, unique=True, default='RX-1001')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='prescriptions')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='prescriptions')
    appointment = models.ForeignKey(Appointment, on_delete=models.SET_NULL, null=True, blank=True, related_name='prescriptions')
    date = models.DateField(auto_now_add=True)
    diagnosis = models.CharField(max_length=255)
    general_instructions = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    dispensed_date = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.prescription_number} for {self.patient.name} by Dr. {self.doctor.name}"


class PrescriptionItem(models.Model):
    prescription = models.ForeignKey(Prescription, on_delete=models.CASCADE, related_name='items')
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    dosage = models.CharField(max_length=100, help_text="e.g. 500mg, 1 tablet")
    frequency = models.CharField(max_length=100, help_text="e.g. 1-0-1 (Morning, Night)")
    duration = models.CharField(max_length=50, help_text="e.g. 5 days, 2 weeks")
    quantity = models.IntegerField(default=10, help_text="Total units prescribed")
    instructions = models.CharField(max_length=200, blank=True, null=True, help_text="e.g. After food")
    is_dispensed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.medicine.name} - {self.dosage} ({self.frequency})"
