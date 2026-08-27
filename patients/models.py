from django.db import models
from django.conf import settings  # Point to our custom Stage 4 user model
from doctors.models import Doctor

class Patient(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]
    BLOOD_GROUPS = [
        ('A+', 'A+'),
        ('A-', 'A-'),
        ('B+', 'B+'),
        ('B-', 'B-'),
        ('AB+', 'AB+'),
        ('AB-', 'AB-'),
        ('O+', 'O+'),
        ('O-', 'O-'),
        ('Unknown', 'Unknown'),
    ]

    # Replaced default 'User' with settings.AUTH_USER_MODEL to avoid crashes
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name='patient_profile')
    patient_id = models.CharField(max_length=20, unique=True, default='PAT-1001')
    name = models.CharField(max_length=120)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='Male')
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    blood_group = models.CharField(max_length=10, choices=BLOOD_GROUPS, default='Unknown')
    allergies = models.TextField(blank=True, null=True, default="None Known")
    emergency_contact = models.CharField(max_length=120, blank=True, null=True)
    emergency_phone = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.patient_id} - {self.name}"

    @property
    def age(self):
        if self.date_of_birth:
            import datetime
            today = datetime.date.today()
            return today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
        return None


class MedicalRecord(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='medical_records')
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True, related_name='created_records')
    record_date = models.DateField(auto_now_add=True)
    symptoms = models.TextField()
    blood_pressure = models.CharField(max_length=20, blank=True, null=True, help_text="e.g. 120/80 mmHg")
    heart_rate = models.IntegerField(blank=True, null=True, help_text="bpm")
    temperature = models.DecimalField(max_digits=4, decimal_places=1, blank=True, null=True, help_text="°F")
    weight = models.DecimalField(max_digits=5, decimal_places=1, blank=True, null=True, help_text="kg")
    height = models.DecimalField(max_digits=5, decimal_places=1, blank=True, null=True, help_text="cm")
    diagnosis = models.TextField()
    treatment_notes = models.TextField()
    follow_up_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"EHR: {self.patient.name} - {self.record_date} ({self.diagnosis[:30]})"

    @property
    def bmi(self):
        if self.weight and self.height:
            h_m = float(self.height) / 100.0
            if h_m > 0:
                return round(float(self.weight) / (h_m * h_m), 1)
        return None


class Prescription(models.Model):
    # Added unique related_names to avoid colliding names with the pharmacy app
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='patient_prescriptions')
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True, related_name='doctor_prescriptions')
    date_prescribed = models.DateField(auto_now_add=True)
    medicine_name = models.CharField(max_length=150)
    dosage = models.CharField(max_length=100)
    duration = models.CharField(max_length=50)
    instructions = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_prescribed']

    def __str__(self):
        return f"Prescription: {self.medicine_name} for {self.patient.name}"
