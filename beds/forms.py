from django import forms
from .models import Bed, Admission

class BedForm(forms.ModelForm):
    class Meta:
        model = Bed
        fields = ['bed_number', 'bed_type', 'ward', 'floor', 'daily_charge', 'status', 'description']
        widgets = {
            'bed_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. ICU-01, GEN-102'}),
            'bed_type': forms.Select(attrs={'class': 'form-select'}),
            'ward': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ward / Wing Name'}),
            'floor': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ground Floor, 2nd Floor'}),
            'daily_charge': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '1000.00'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class AdmissionForm(forms.ModelForm):
    class Meta:
        model = Admission
        fields = ['patient', 'bed', 'doctor', 'reason']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'bed': forms.Select(attrs={'class': 'form-select'}),
            'doctor': forms.Select(attrs={'class': 'form-select'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Primary clinical reason for inpatient hospital admission'}),
        }
