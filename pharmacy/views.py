import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone

from .models import Medicine, Prescription, PrescriptionItem
from .forms import MedicineForm, PrescriptionForm
from patients.models import Patient
from doctors.models import Doctor
from accounts.decorators import role_required, staff_required, doctor_required, pharmacist_required
from accounts.models import AuditLog, Notification

@login_required
@staff_required
def medicine_inventory(request):
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()
    filter_stock = request.GET.get('stock', '').strip()

    medicines = Medicine.objects.all()

    if query:
        medicines = medicines.filter(
            Q(name__icontains=query) |
            Q(generic_name__icontains=query) |
            Q(batch_number__icontains=query)
        )
    if category:
        medicines = medicines.filter(category=category)
    
    total_medicines = Medicine.objects.count()
    low_stock_medicines = [m for m in medicines if m.is_low_stock]
    expired_medicines = [m for m in medicines if m.is_expired]

    if filter_stock == 'low':
        medicines = [m for m in medicines if m.is_low_stock]
    elif filter_stock == 'expired':
        medicines = [m for m in medicines if m.is_expired]

    categories = Medicine.CATEGORY_CHOICES

    return render(request, 'pharmacy/inventory.html', {
        'medicines': medicines,
        'categories': categories,
        'query': query,
        'selected_category': category,
        'filter_stock': filter_stock,
        'total_medicines': total_medicines,
        'low_stock_count': len(low_stock_medicines),
        'expired_count': len(expired_medicines),
    })


@login_required
@staff_required
def medicine_create(request):
    if request.method == 'POST':
        form = MedicineForm(request.POST)
        if form.is_valid():
            med = form.save(commit=False)
            count = Medicine.objects.count() + 1001
            med.medicine_code = f"MED-{count}"
            med.save()

            AuditLog.objects.create(
                user=request.user,
                action=f"Added Medicine: {med.name} (Batch: {med.batch_number}, Qty: {med.quantity})",
                module="Pharmacy"
            )
            messages.success(request, f"Medicine '{med.name}' added to inventory!")
            return redirect('medicine_inventory')
    else:
        form = MedicineForm()

    return render(request, 'pharmacy/medicine_form.html', {'form': form, 'title': 'Add New Medicine to Stock'})


@login_required
@staff_required
def medicine_edit(request, pk):
    med = get_object_or_404(Medicine, pk=pk)
    if request.method == 'POST':
        form = MedicineForm(request.POST, instance=med)
        if form.is_valid():
            form.save()
            messages.success(request, f"Medicine '{med.name}' updated successfully.")
            return redirect('medicine_inventory')
    else:
        form = MedicineForm(instance=med)

    return render(request, 'pharmacy/medicine_form.html', {'form': form, 'title': f'Edit Medicine: {med.name}'})


# --- STAGE 9: PRESCRIPTIONS ---

@login_required
def prescription_list(request):
    try:
        user_role = request.user.userprofile.role
    except Exception:
        user_role = 'Patient'

    if user_role == 'Patient' and not request.user.is_superuser:
        try:
            pat = Patient.objects.get(user=request.user)
            prescriptions = Prescription.objects.filter(patient=pat)
        except Patient.DoesNotExist:
            pat = Patient.objects.filter(email=request.user.email).first()
            prescriptions = Prescription.objects.filter(patient=pat) if pat else Prescription.objects.none()
    elif user_role == 'Doctor':
        try:
            doc = request.user.doctor_profile
            prescriptions = Prescription.objects.filter(doctor=doc)
        except Exception:
            prescriptions = Prescription.objects.all()
    else:
        prescriptions = Prescription.objects.all()

    return render(request, 'pharmacy/prescription_list.html', {'prescriptions': prescriptions})


@login_required
@doctor_required
def create_prescription(request, patient_id=None):
    initial = {}
    if patient_id:
        patient = get_object_or_404(Patient, pk=patient_id)
        initial['patient'] = patient

    try:
        doctor = request.user.doctor_profile
        initial['doctor'] = doctor
    except Exception:
        pass

    medicines = Medicine.objects.filter(quantity__gt=0)

    if request.method == 'POST':
        form = PrescriptionForm(request.POST)
        if form.is_valid():
            prescription = form.save(commit=False)
            count = Prescription.objects.count() + 1001
            prescription.prescription_number = f"RX-{count}"
            prescription.save()

            # Process dynamic medicine rows
            med_ids = request.POST.getlist('medicine_id[]')
            dosages = request.POST.getlist('dosage[]')
            frequencies = request.POST.getlist('frequency[]')
            durations = request.POST.getlist('duration[]')
            quantities = request.POST.getlist('quantity[]')
            instructions = request.POST.getlist('instructions[]')

            for i in range(len(med_ids)):
                if med_ids[i]:
                    med = get_object_or_404(Medicine, pk=med_ids[i])
                    qty = int(quantities[i]) if quantities[i] else 1
                    PrescriptionItem.objects.create(
                        prescription=prescription,
                        medicine=med,
                        dosage=dosages[i] if i < len(dosages) else "1 tab",
                        frequency=frequencies[i] if i < len(frequencies) else "1-0-1",
                        duration=durations[i] if i < len(durations) else "5 days",
                        quantity=qty,
                        instructions=instructions[i] if i < len(instructions) else "After food"
                    )

            AuditLog.objects.create(
                user=request.user,
                action=f"Created Prescription #{prescription.prescription_number} for {prescription.patient.name}",
                module="Prescriptions"
            )

            # Notify patient
            if prescription.patient.user:
                Notification.objects.create(
                    recipient=prescription.patient.user,
                    title="New Prescription Issued",
                    message=f"Dr. {prescription.doctor.name} issued a new prescription #{prescription.prescription_number}.",
                    notification_type="info"
                )

            messages.success(request, f"Prescription #{prescription.prescription_number} created successfully!")
            return redirect('prescription_detail', pk=prescription.pk)
    else:
        form = PrescriptionForm(initial=initial)

    return render(request, 'pharmacy/prescription_form.html', {
        'form': form,
        'medicines': medicines,
        'title': 'Create Electronic Prescription (e-RX)'
    })


@login_required
def prescription_detail(request, pk):
    prescription = get_object_or_404(Prescription, pk=pk)
    # Check patient privacy
    if request.user.userprofile.role == 'Patient' and not request.user.is_superuser:
        if prescription.patient.user != request.user and prescription.patient.email != request.user.email:
            messages.error(request, "Access restricted to your own prescriptions.")
            return redirect('dashboard_redirect')

    return render(request, 'pharmacy/prescription_detail.html', {'prescription': prescription})


@login_required
@pharmacist_required
def dispense_prescription(request, pk):
    """Dispenses prescription medicines, automatically deducting stock inventory (Stage 11)"""
    prescription = get_object_or_404(Prescription, pk=pk)

    if prescription.status == 'Dispensed':
        messages.warning(request, "This prescription has already been dispensed.")
        return redirect('prescription_detail', pk=prescription.pk)

    # Check and deduct stock
    insufficient_stock = []
    for item in prescription.items.all():
        if item.medicine.quantity < item.quantity:
            insufficient_stock.append(f"{item.medicine.name} (Need {item.quantity}, have {item.medicine.quantity})")

    if insufficient_stock:
        messages.error(request, f"Cannot dispense! Low stock for: {', '.join(insufficient_stock)}")
        return redirect('prescription_detail', pk=prescription.pk)

    # Perform stock deduction
    for item in prescription.items.all():
        item.medicine.quantity -= item.quantity
        item.medicine.save()
        item.is_dispensed = True
        item.save()

    prescription.status = 'Dispensed'
    prescription.dispensed_date = timezone.now()
    prescription.save()

    AuditLog.objects.create(
        user=request.user,
        action=f"Dispensed Prescription #{prescription.prescription_number} for {prescription.patient.name}",
        module="Pharmacy Dispensation"
    )

    messages.success(request, f"Prescription #{prescription.prescription_number} successfully dispensed and inventory stocks updated!")
    return redirect('prescription_detail', pk=prescription.pk)
