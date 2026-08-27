from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponseForbidden, JsonResponse  
from django.views.decorators.csrf import csrf_exempt  
import json  
from .models import Patient, MedicalRecord, Prescription  
from .forms import PatientForm, MedicalRecordForm, PrescriptionForm  
from accounts.decorators import role_required, staff_required, doctor_required
from accounts.models import AuditLog

@login_required
@staff_required
def patient_list(request):
    query = request.GET.get('q', '').strip()
    blood_group = request.GET.get('blood_group', '').strip()
    gender = request.GET.get('gender', '').strip()
    patients = Patient.objects.all()
    if query:
        patients = patients.filter(
            Q(name__icontains=query) | Q(patient_id__icontains=query) |
            Q(phone__icontains=query) | Q(email__icontains=query)
        )
    if blood_group:
        patients = patients.filter(blood_group=blood_group)
    if gender:
        patients = patients.filter(gender=gender)
    total_patients = Patient.objects.count()
    return render(request, 'patients/patient_list.html', {
        'patients': patients, 'query': query, 'selected_blood': blood_group,
        'selected_gender': gender, 'total_patients': total_patients,
    })

@login_required
@staff_required
def patient_create(request):
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            patient = form.save(commit=False)
            count = Patient.objects.count() + 1001
            patient.patient_id = f"PAT-{count}"
            patient.save()
            AuditLog.objects.create(
                user=request.user,
                action=f"Registered Patient: {patient.name} ({patient.patient_id})",
                module="Patient Management"
            )
            messages.success(request, f"Patient {patient.name} registered with ID {patient.patient_id}!")
            return redirect('patient_detail', pk=patient.pk)
    else:
        form = PatientForm()
    return render(request, 'patients/patient_form.html', {'form': form, 'title': 'Register New Patient'})

@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    try:
        user_role = request.user.userprofile.role
    except Exception:
        user_role = 'Patient'
    if user_role == 'Patient' and not request.user.is_superuser:
        if patient.user != request.user and patient.email != request.user.email:
            messages.error(request, "Access Restricted: You can only view your own medical records.")
            return redirect('dashboard_redirect')
    medical_records = patient.medical_records.all()
    appointments = patient.appointments.all()
    prescriptions = patient.patient_prescriptions.all()  
    lab_reports = patient.lab_reports.all()
    bills = patient.bills.all()
    admissions = patient.admissions.all()
    return render(request, 'patients/patient_detail.html', {
        'patient': patient, 'medical_records': medical_records, 'appointments': appointments,
        'prescriptions': prescriptions, 'lab_reports': lab_reports, 'bills': bills, 'admissions': admissions,
    })

@login_required
@staff_required
def patient_edit(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, f"Patient details for {patient.name} updated successfully.")
            return redirect('patient_detail', pk=patient.pk)
    else:
        form = PatientForm(instance=patient)
    return render(request, 'patients/patient_form.html', {'form': form, 'patient': patient, 'title': f'Edit Patient: {patient.name}'})

@login_required
@staff_required
def patient_delete(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        name = patient.name
        pid = patient.patient_id
        patient.delete()
        AuditLog.objects.create(
            user=request.user,
            action=f"Deleted Patient: {name} ({pid})",
            module="Patient Management"
        )
        messages.success(request, f"Patient {name} ({pid}) deleted successfully.")
        return redirect('patient_list')
    return render(request, 'patients/patient_confirm_delete.html', {'patient': patient})

@login_required
@staff_required
def medical_record_list(request):
    records = MedicalRecord.objects.all().select_related('patient', 'doctor')
    return render(request, 'patients/medical_record_list.html', {'records': records})

@login_required
def my_medical_records(request):
    try:
        patient = Patient.objects.get(user=request.user)
    except Patient.DoesNotExist:
        try:
            patient = Patient.objects.filter(email=request.user.email).first()
        except Exception:
            patient = None
    if not patient:
        messages.info(request, "No medical records found for your account yet.")
        records = []
    else:
        records = patient.medical_records.all()
    return render(request, 'patients/my_medical_records.html', {'records': records, 'patient': patient})

@login_required
@doctor_required
def medical_record_create(request, patient_id=None):
    initial = {}
    if patient_id:
        patient = get_object_or_404(Patient, pk=patient_id)
        initial['patient'] = patient
    try:
        doctor = request.user.doctor_profile
        initial['doctor'] = doctor
    except Exception:
        pass
    if request.method == 'POST':
        form = MedicalRecordForm(request.POST)
        if form.is_valid():
            record = form.save()
            AuditLog.objects.create(
                user=request.user,
                action=f"Created Medical Record for {record.patient.name}",
                module="EHR Medical Records"
            )
            messages.success(request, f"Medical Record saved for patient {record.patient.name}!")
            return redirect('patient_detail', pk=record.patient.pk)
    else:
        form = MedicalRecordForm(initial=initial)
    return render(request, 'patients/medical_record_form.html', {'form': form, 'title': 'Create Clinical EHR Record'})

@login_required
def medical_record_detail(request, pk):
    record = get_object_or_404(MedicalRecord, pk=pk)
    if request.user.userprofile.role == 'Patient' and not request.user.is_superuser:
        if record.patient.user != request.user and record.patient.email != request.user.email:
            messages.error(request, "Access restricted to your own records.")
            return redirect('dashboard_redirect')
    return render(request, 'patients/medical_record_detail.html', {'record': record})

@login_required
@doctor_required
def prescription_create(request, patient_id=None):
    initial = {}
    if patient_id:
        patient = get_object_or_404(Patient, pk=patient_id)
        initial['patient'] = patient
    try:
        doctor = request.user.doctor_profile
        initial['doctor'] = doctor
    except Exception:
        pass
    if request.method == 'POST':
        form = PrescriptionForm(request.POST)
        if form.is_valid():
            prescription = form.save()
            AuditLog.objects.create(
                user=request.user,
                action=f"Prescribed {prescription.medicine_name} for Patient: {prescription.patient.name}",
                module="Prescriptions"
            )
            messages.success(request, "Prescription successfully recorded.")
            return redirect('patient_detail', pk=prescription.patient.pk)
    else:
        form = PrescriptionForm(initial=initial)
    return render(request, 'patients/prescription_form.html', {'form': form})

@login_required
def triage_form_view(request):
    return render(request, 'patients/triage.html')

@csrf_exempt
def evaluate_triage_priority(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST method is allowed'}, status=405)
    try:
        body = json.loads(request.body)
        symptoms = str(body.get('symptoms', '')).lower()
        spo2 = float(body['spo2'])
        heart_rate = float(body['heart_rate'])
        breathing_difficulty = str(body.get('breathing_difficulty', 'no')).lower() == 'yes'
        age = int(body['age'])
        existing_conditions = str(body.get('existing_conditions', '')).lower()

        if spo2 <= 88 or heart_rate >= 125 or breathing_difficulty:
            priority = "HIGH"
            color = "#de2c2c"
        elif (88 < spo2 <= 94) or (100 <= heart_rate < 125) or ("chest pain" in symptoms) or (age >= 65 and existing_conditions != "none"):
            priority = "MEDIUM"
            color = "#e67e22"
        else:
            priority = "LOW"
            color = "#27ae60"

        return JsonResponse({
            "status": "success",
            "priority": priority,
            "badge_color": color,
            "clinical_guidance": "Notice: This algorithmic output functions as clinical decision support only."
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
