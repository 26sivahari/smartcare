from decimal import Decimal
from django.test import TestCase
from patients.models import Patient
from billing.models import Bill, BillItem

class BillingTestCase(TestCase):
    def setUp(self):
        self.patient = Patient.objects.create(
            patient_id='PAT-777',
            name='Billing Test Patient',
            phone='9998887776',
            gender='Female'
        )

    def test_bill_calculation(self):
        bill = Bill.objects.create(
            invoice_number='INV-TEST-01',
            patient=self.patient,
            consultation_charges=Decimal('500.00'),
            lab_charges=Decimal('300.00'),
            pharmacy_charges=Decimal('200.00'),
            discount=Decimal('100.00'),
            tax_percentage=Decimal('10.00')
        )
        bill.calculate_totals()
        bill.save()
        # Subtotal: 1000 - 100 = 900. Tax: 10% of 900 = 90. Total = 990.00
        self.assertEqual(bill.total_amount, Decimal('990.00'))
        self.assertEqual(bill.payment_status, 'Unpaid')
