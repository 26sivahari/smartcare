from django import forms
from .models import Patient, MedicalRecord, Prescription

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = [
            'name', 'date_of_birth', 'gender', 'phone', 
            'email', 'address', 'blood_group', 'allergies', 
            'emergency_contact', 'emergency_phone'
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 2}),
            'allergies': forms.Textarea(attrs={'rows': 2}),
        }

class MedicalRecordForm(forms.ModelForm):
    class Meta:
        model = MedicalRecord
        fields = [
            'patient', 'doctor', 'symptoms', 'blood_pressure', 'heart_rate', 
            'temperature', 'weight', 'height', 'diagnosis', 
            'treatment_notes', 'follow_up_date'
        ]
        widgets = {
            'follow_up_date': forms.DateInput(attrs={'type': 'date'}),
            'symptoms': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Active symptoms...'}),
            'diagnosis': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Clinical assessment...'}),
            'treatment_notes': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Prescriptions & plans...'}),
        }

# ➕ ADDED FOR STAGE 10:
class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ['patient', 'doctor', 'medicine_name', 'dosage', 'duration', 'instructions']
        widgets = {
            'medicine_name': forms.TextInput(attrs={'placeholder': 'e.g., Medicine A'}),
            'dosage': forms.TextInput(attrs={'placeholder': 'e.g., As prescribed / 1 tablet twice a day'}),
            'duration': forms.TextInput(attrs={'placeholder': 'e.g., 5 days'}),
            'instructions': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Take after food...'}),
        }
