from django import forms
from .models import Medicine, Prescription, PrescriptionItem

class MedicineForm(forms.ModelForm):
    class Meta:
        model = Medicine
        fields = [
            'name', 'generic_name', 'category', 'batch_number',
            'quantity', 'reorder_level', 'unit_price', 'expiry_date',
            'manufacturer', 'description'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Brand / Trade Name'}),
            'generic_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Chemical / Generic Name'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'batch_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'BATCH-XXXX'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Stock Units'}),
            'reorder_level': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '20'}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Price per unit'}),
            'expiry_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'manufacturer': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Manufacturer Name'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ['patient', 'doctor', 'diagnosis', 'general_instructions']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'doctor': forms.Select(attrs={'class': 'form-select'}),
            'diagnosis': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Primary Diagnosis'}),
            'general_instructions': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Dietary guidelines, precautions, rest advice'}),
        }
