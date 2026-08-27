from django import forms
from .models import Bill, Payment

class BillForm(forms.ModelForm):
    class Meta:
        model = Bill
        fields = [
            'patient', 'consultation_charges', 'lab_charges',
            'pharmacy_charges', 'bed_charges', 'other_charges',
            'discount', 'tax_percentage', 'payment_method', 'due_date', 'notes'
        ]
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'consultation_charges': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'lab_charges': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'pharmacy_charges': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'bed_charges': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'other_charges': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'discount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'tax_percentage': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Optional invoice remarks / insurance policy details'}),
        }

class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['amount', 'payment_method', 'transaction_id', 'notes']
        widgets = {
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
            'transaction_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'UPI Ref / Cheque No / Card Auth Code'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
