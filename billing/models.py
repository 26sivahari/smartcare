from decimal import Decimal
from django.db import models
from django.conf import settings  # 🔄 FIXED: Point to our custom Stage 4 user model
from django.utils import timezone
from patients.models import Patient
from beds.models import Admission

class Bill(models.Model):
    STATUS_CHOICES = [
        ('Unpaid', 'Unpaid / Pending'),
        ('Partial', 'Partially Paid'),
        ('Paid', 'Fully Paid'),
    ]
    PAYMENT_METHODS = [
        ('Cash', 'Cash'),
        ('Card', 'Credit / Debit Card'),
        ('UPI', 'UPI / QR Code'),
        ('Insurance', 'Health Insurance / TPA'),
        ('Net Banking', 'Net Banking / Wire'),
    ]

    invoice_number = models.CharField(max_length=20, unique=True, default='INV-1001')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='bills')
    admission = models.ForeignKey(Admission, on_delete=models.SET_NULL, null=True, blank=True, related_name='bills')
    bill_date = models.DateField(default=timezone.now)
    due_date = models.DateField(null=True, blank=True)
    
    # Financial line totals matching Stage 14 Categories
    consultation_charges = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    lab_charges = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    pharmacy_charges = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    bed_charges = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    other_charges = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('5.00'))
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    
    payment_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Unpaid')
    payment_method = models.CharField(max_length=30, choices=PAYMENT_METHODS, default='Cash')
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.invoice_number} - {self.patient.name} (Rs. {self.total_amount}) [{self.payment_status}]"

    def calculate_totals(self):
        c_charges = Decimal(str(self.consultation_charges or '0.00'))
        l_charges = Decimal(str(self.lab_charges or '0.00'))
        p_charges = Decimal(str(self.pharmacy_charges or '0.00'))
        b_charges = Decimal(str(self.bed_charges or '0.00'))
        o_charges = Decimal(str(self.other_charges or '0.00'))
        disc = Decimal(str(self.discount or '0.00'))
        tax_pct = Decimal(str(self.tax_percentage or '5.00'))

        subtotal = c_charges + l_charges + p_charges + b_charges + o_charges
        taxable = max(Decimal('0.00'), subtotal - disc)
        tax = taxable * (tax_pct / Decimal('100.00'))
        self.total_amount = round(taxable + tax, 2)
        
        paid = Decimal(str(self.paid_amount or '0.00'))
        if paid >= self.total_amount and self.total_amount > 0:
            self.payment_status = 'Paid'
        elif paid > 0:
            self.payment_status = 'Partial'
        else:
            self.payment_status = 'Unpaid'
        return self.total_amount

    @property
    def due_amount(self):
        tot = Decimal(str(self.total_amount or '0.00'))
        pd = Decimal(str(self.paid_amount or '0.00'))
        return max(Decimal('0.00'), tot - pd)


class BillItem(models.Model):
    bill = models.ForeignKey(Bill, on_delete=models.CASCADE, related_name='items')
    item_name = models.CharField(max_length=150)
    category = models.CharField(max_length=50, default='General')
    quantity = models.IntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.item_name} x {self.quantity} = {self.total_price}"


class Payment(models.Model):
    bill = models.ForeignKey(Bill, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(default=timezone.now)
    payment_method = models.CharField(max_length=30, choices=Bill.PAYMENT_METHODS, default='Cash')
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    # 🔄 FIXED: Pointed to settings.AUTH_USER_MODEL to prevent auth mapping conflicts
    received_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['-payment_date']

    def __str__(self):
        return f"Payment of Rs. {self.amount} for {self.bill.invoice_number}"
