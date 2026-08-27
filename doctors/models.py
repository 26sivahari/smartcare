from django.db import models
from django.conf import settings  # Connects to your custom Stage 4 user profile system

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    icon = models.CharField(max_length=50, default='fa-heartbeat', help_text="FontAwesome icon class name e.g. fa-stethoscope, fa-brain, fa-heartbeat")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Doctor(models.Model):
    # Connected directly to settings.AUTH_USER_MODEL to support custom user roles
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name='doctor_profile')
    doctor_code = models.CharField(max_length=20, unique=True, default='DOC-001')
    name = models.CharField(max_length=120)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='doctors')
    specialization = models.CharField(max_length=120)
    qualification = models.CharField(max_length=150, default='MBBS, MD')
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    experience = models.IntegerField(help_text="Years of clinical experience", default=5)
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, default=500.00)
    availability = models.CharField(max_length=150, default="Mon - Sat (09:00 AM - 05:00 PM)")
    room_number = models.CharField(max_length=50, default="Room 101")
    bio = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Dr. {self.name} ({self.specialization})"

class DoctorSchedule(models.Model):
    DAYS = [
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
        ('Sunday', 'Sunday'),
    ]
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='schedules')
    day_of_week = models.CharField(max_length=15, choices=DAYS)
    start_time = models.TimeField()
    end_time = models.TimeField()
    slot_duration = models.IntegerField(default=20, help_text="Slot duration in minutes")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.doctor.name} - {self.day_of_week} ({self.start_time} to {self.end_time})"
