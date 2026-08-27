from django.db import models
from patients.models import Patient
from doctors.models import Doctor, Department

class Appointment(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending Review'),
        ('Confirmed', 'Confirmed'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    ]
    PRIORITY_CHOICES = [
        ('Low', 'Low Priority (Routine)'),
        ('Normal', 'Normal'),
        ('High', 'High Priority (Urgent)'),
        ('Emergency', 'Emergency / Critical'),
    ]

    appointment_number = models.CharField(max_length=20, unique=True, default='APT-1001')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    date = models.DateField()
    time = models.TimeField()
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    priority = models.CharField(max_length=15, choices=PRIORITY_CHOICES, default='Normal')
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-time']

    def __str__(self):
        return f"{self.appointment_number}: {self.patient.name} with Dr. {self.doctor.name} on {self.date}"
