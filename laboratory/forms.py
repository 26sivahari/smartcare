from django import forms
from .models import LabTest, LabReport

class LabTestForm(forms.ModelForm):
    class Meta:
        model = LabTest
        fields = ['name', 'category', 'price', 'sample_type', 'normal_range', 'unit', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Complete Blood Count (CBC)'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '350.00'}),
            'sample_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Blood, Urine, Serum'}),
            'normal_range': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 13.5 - 17.5 g/dL'}),
            'unit': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'mg/dL, g/dL, /uL'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class LabOrderForm(forms.ModelForm):
    class Meta:
        model = LabReport
        fields = ['patient', 'doctor', 'test']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'doctor': forms.Select(attrs={'class': 'form-select'}),
            'test': forms.Select(attrs={'class': 'form-select'}),
        }

class LabResultEntryForm(forms.ModelForm):
    class Meta:
        model = LabReport
        fields = ['result_value', 'is_normal', 'technician_remarks', 'status']
        widgets = {
            'result_value': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Measured result value (e.g. 14.2)'}),
            'is_normal': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'technician_remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Technician observations, morphology remarks...'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }
