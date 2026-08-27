from django import forms
from .models import Department, Doctor, DoctorSchedule

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'description', 'icon']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Cardiology, Neurology'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Department description'}),
            'icon': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'fa-heartbeat, fa-stethoscope, fa-brain'}),
        }

class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = [
            'name', 'department', 'specialization', 'qualification',
            'phone', 'email', 'experience', 'consultation_fee',
            'availability', 'room_number', 'bio'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'specialization': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Senior Interventional Cardiologist'}),
            'qualification': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. MBBS, MD, DM (Cardiology)'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 98765 00001'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'doctor@smartcare.org'}),
            'experience': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Years of experience'}),
            'consultation_fee': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '500.00'}),
            'availability': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Mon - Sat (09:00 AM - 05:00 PM)'}),
            'room_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Cabin 204, 2nd Floor'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Professional summary'}),
        }
