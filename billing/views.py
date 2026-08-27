import uuid
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum
from django.utils import timezone

from .models import Bill, BillItem, Payment
from .forms import BillForm, PaymentForm
from patients.models import Patient
from accounts.decorators import role_required, staff_required
from accounts.models import AuditLog, Notification

@login_required
def bill_list(request):
    try:
        user_role = request.user.userprofile.role
    except Exception:
        user_role = 'Patient'

    if user_role == 'Patient' and not request.user.is_superuser:
        try:
            pat = Patient.objects.get(user=request.user)
            bills = Bill.objects.filter(patient=pat)
        except Patient.DoesNotExist:
            pat = Patient.objects.filter(email=request.user.email).first()
            bills = Bill.objects.filter(patient=pat) if pat else Bill.objects.none()
    else:
        bills = Bill.objects.all()

    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()

    if query:
        bills = bills.filter(
            Q(invoice_number__icontains=query) |
            Q(patient__name__icontains=query) |
            Q(patient__patient_id__icontains=query)
        )
    if status_filter:
        bills = bills.filter(payment_status=status_filter)

    total_revenue = bills.aggregate(total=Sum('paid_amount'))['total'] or Decimal('0.00')
    pending_revenue = bills.aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')

    return render(request, 'billing/bill_list.html', {
        'bills': bills,
        'query': query,
        'status_filter': status_filter,
        'total_revenue': total_revenue,
        'pending_revenue': pending_revenue,
    })


@login_required
@staff_required
def create_bill(request, patient_id=None):
    initial = {}
    if patient_id:
        initial['patient'] = get_object_or_404(Patient, pk=patient_id)

    if request.method == 'POST':
        form = BillForm(request.POST)
        if form.is_valid():
            bill = form.save(commit=False)
            count = Bill.objects.count() + 1001
            bill.invoice_number = f"INV-{count}"
            bill.calculate_totals()
            bill.save()

            # Create line items
            if bill.consultation_charges > 0:
                BillItem.objects.create(bill=bill, item_name="Doctor Consultation Fee", category="Consultation", quantity=1, unit_price=bill.consultation_charges, total_price=bill.consultation_charges)
            if bill.lab_charges > 0:
                BillItem.objects.create(bill=bill, item_name="Diagnostic & Pathology Lab Charges", category="Lab", quantity=1, unit_price=bill.lab_charges, total_price=bill.lab_charges)
            if bill.pharmacy_charges > 0:
                BillItem.objects.create(bill=bill, item_name="Pharmacy & Prescription Medications", category="Pharmacy", quantity=1, unit_price=bill.pharmacy_charges, total_price=bill.pharmacy_charges)
            if bill.bed_charges > 0:
                BillItem.objects.create(bill=bill, item_name="Inpatient Room & Bed Charges", category="Room/Bed", quantity=1, unit_price=bill.bed_charges, total_price=bill.bed_charges)
            if bill.other_charges > 0:
                BillItem.objects.create(bill=bill, item_name="Miscellaneous Hospital Charges & Supplies", category="Other", quantity=1, unit_price=bill.other_charges, total_price=bill.other_charges)

            AuditLog.objects.create(
                user=request.user,
                action=f"Created Invoice #{bill.invoice_number} for {bill.patient.name} (Rs. {bill.total_amount})",
                module="Billing"
            )

            # Notify patient
            if bill.patient.user:
                Notification.objects.create(
                    recipient=bill.patient.user,
                    title="New Hospital Invoice Generated",
                    message=f"Invoice #{bill.invoice_number} for Rs. {bill.total_amount} is ready.",
                    notification_type="warning" if bill.payment_status == 'Unpaid' else "info"
                )

            messages.success(request, f"Invoice #{bill.invoice_number} created successfully for total Rs. {bill.total_amount}!")
            return redirect('bill_detail', pk=bill.pk)
    else:
        form = BillForm(initial=initial)

    return render(request, 'billing/create_bill.html', {'form': form, 'title': 'Generate Composite Invoice'})


@login_required
def bill_detail(request, pk):
    bill = get_object_or_404(Bill, pk=pk)
    # Patient privacy
    if request.user.userprofile.role == 'Patient' and not request.user.is_superuser:
        if bill.patient.user != request.user and bill.patient.email != request.user.email:
            messages.error(request, "Access restricted to your own invoices.")
            return redirect('dashboard_redirect')

    items = bill.items.all()
    payments = bill.payments.all()

    return render(request, 'billing/bill_detail.html', {
        'bill': bill,
        'items': items,
        'payments': payments,
    })


@login_required
@staff_required
def record_payment(request, pk):
    bill = get_object_or_404(Bill, pk=pk)
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.bill = bill
            payment.received_by = request.user
            payment.save()

            # Update bill paid amount and recalculate
            bill.paid_amount += payment.amount
            bill.calculate_totals()
            bill.save()

            AuditLog.objects.create(
                user=request.user,
                action=f"Recorded Payment of Rs. {payment.amount} for Invoice #{bill.invoice_number}",
                module="Billing Payments"
            )

            # Notify patient
            if bill.patient.user:
                Notification.objects.create(
                    recipient=bill.patient.user,
                    title="Payment Received",
                    message=f"Received payment of Rs. {payment.amount} for Invoice #{bill.invoice_number}. Current status: {bill.payment_status}.",
                    notification_type="success"
                )

            messages.success(request, f"Payment of Rs. {payment.amount} recorded! Invoice status is now {bill.payment_status}.")
            return redirect('bill_detail', pk=bill.pk)
    else:
        form = PaymentForm(initial={'amount': bill.due_amount})

    return render(request, 'billing/record_payment.html', {'form': form, 'bill': bill})
