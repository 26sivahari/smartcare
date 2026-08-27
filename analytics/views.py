import json
from decimal import Decimal
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Sum, Q
from django.utils import timezone
import datetime

from accounts.models import UserProfile, AuditLog, Notification
from patients.models import Patient, MedicalRecord
from doctors.models import Doctor, Department
from appointments.models import Appointment
from laboratory.models import LabTest, LabReport
from pharmacy.models import Medicine, Prescription, PrescriptionItem
from beds.models import Bed, Admission
from billing.models import Bill, Payment
from accounts.decorators import role_required, admin_required, doctor_required, patient_required, receptionist_required, lab_staff_required, pharmacist_required

# --- STAGE 14: ROLE-SPECIFIC DASHBOARDS ---

@login_required
def admin_dashboard(request):
    today = timezone.now().date()
    
    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.count()
    total_beds = Bed.objects.count()
    occupied_beds = Bed.objects.filter(status='Occupied').count()
    occupancy_pct = round((occupied_beds / total_beds * 100), 1) if total_beds > 0 else 0
    
    total_revenue = Bill.objects.aggregate(total=Sum('paid_amount'))['total'] or Decimal('0.00')
    today_appointments = Appointment.objects.filter(date=today).count()
    pending_labs = LabReport.objects.filter(status='Requested').count()

    recent_appointments = Appointment.objects.select_related('patient', 'doctor').all()[:6]
    recent_patients = Patient.objects.all()[:5]
    active_admissions = Admission.objects.filter(status='Admitted').select_related('patient', 'bed')[:5]

    # Department distribution for Chart.js
    dept_data = list(Department.objects.annotate(doc_count=Count('doctors')).values('name', 'doc_count'))
    dept_labels = [d['name'] for d in dept_data]
    dept_counts = [d['doc_count'] for d in dept_data]

    # Status distribution for appointments
    appt_status_data = list(Appointment.objects.values('status').annotate(count=Count('id')))
    appt_status_labels = [s['status'] for s in appt_status_data]
    appt_status_counts = [s['count'] for s in appt_status_data]

    return render(request, 'dashboards/admin_dashboard.html', {
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'total_beds': total_beds,
        'occupied_beds': occupied_beds,
        'occupancy_pct': occupancy_pct,
        'total_revenue': total_revenue,
        'today_appointments': today_appointments,
        'pending_labs': pending_labs,
        'recent_appointments': recent_appointments,
        'recent_patients': recent_patients,
        'active_admissions': active_admissions,
        'dept_labels_json': json.dumps(dept_labels),
        'dept_counts_json': json.dumps(dept_counts),
        'appt_status_labels_json': json.dumps(appt_status_labels),
        'appt_status_counts_json': json.dumps(appt_status_counts),
    })


@login_required
def doctor_dashboard(request):
    today = timezone.now().date()
    try:
        doctor = request.user.doctor_profile
    except Exception:
        doctor = Doctor.objects.first()

    doctor_appts = Appointment.objects.filter(doctor=doctor) if doctor else Appointment.objects.none()
    today_appts = doctor_appts.filter(date=today)
    pending_count = doctor_appts.filter(status='Pending').count()
    completed_count = doctor_appts.filter(status='Completed').count()
    total_my_patients = doctor_appts.values('patient').distinct().count()

    recent_records = MedicalRecord.objects.filter(doctor=doctor)[:5] if doctor else MedicalRecord.objects.none()

    return render(request, 'dashboards/doctor_dashboard.html', {
        'doctor': doctor,
        'today_appts': today_appts,
        'today_count': today_appts.count(),
        'pending_count': pending_count,
        'completed_count': completed_count,
        'total_my_patients': total_my_patients,
        'recent_records': recent_records,
    })


@login_required
def patient_dashboard(request):
    try:
        patient = Patient.objects.get(user=request.user)
    except Patient.DoesNotExist:
        patient = Patient.objects.filter(email=request.user.email).first()

    if patient:
        my_appts = patient.appointments.all()[:5]
        upcoming_appts_count = patient.appointments.filter(status__in=['Pending', 'Confirmed']).count()
        rx_count = patient.prescriptions.count()
        lab_count = patient.lab_reports.count()
        unpaid_bills = patient.bills.filter(payment_status__in=['Unpaid', 'Partial'])
        recent_records = patient.medical_records.all()[:4]
    else:
        my_appts = []
        upcoming_appts_count = 0
        rx_count = 0
        lab_count = 0
        unpaid_bills = []
        recent_records = []

    return render(request, 'dashboards/patient_dashboard.html', {
        'patient': patient,
        'my_appts': my_appts,
        'upcoming_appts_count': upcoming_appts_count,
        'rx_count': rx_count,
        'lab_count': lab_count,
        'unpaid_bills': unpaid_bills,
        'recent_records': recent_records,
    })


@login_required
def receptionist_dashboard(request):
    today = timezone.now().date()
    today_appts = Appointment.objects.filter(date=today).select_related('patient', 'doctor')
    total_today = today_appts.count()
    confirmed_today = today_appts.filter(status='Confirmed').count()
    available_beds = Bed.objects.filter(status='Available').count()
    total_patients = Patient.objects.count()

    recent_registrations = Patient.objects.all()[:6]

    return render(request, 'dashboards/receptionist_dashboard.html', {
        'today_appts': today_appts,
        'total_today': total_today,
        'confirmed_today': confirmed_today,
        'available_beds': available_beds,
        'total_patients': total_patients,
        'recent_registrations': recent_registrations,
    })


@login_required
def lab_dashboard(request):
    pending_reports = LabReport.objects.filter(status__in=['Requested', 'Sample Collected', 'Processing']).select_related('patient', 'test', 'doctor')
    completed_today = LabReport.objects.filter(status='Completed', completed_at__date=timezone.now().date()).count()
    total_tests = LabTest.objects.count()

    return render(request, 'dashboards/lab_dashboard.html', {
        'pending_reports': pending_reports,
        'pending_count': pending_reports.count(),
        'completed_today': completed_today,
        'total_tests': total_tests,
    })


@login_required
def pharmacist_dashboard(request):
    pending_rx = Prescription.objects.filter(status='Pending').select_related('patient', 'doctor')
    low_stock = [m for m in Medicine.objects.all() if m.is_low_stock]
    expired_meds = [m for m in Medicine.objects.all() if m.is_expired]
    total_medicines = Medicine.objects.count()

    return render(request, 'dashboards/pharmacist_dashboard.html', {
        'pending_rx': pending_rx,
        'pending_count': pending_rx.count(),
        'low_stock': low_stock,
        'low_stock_count': len(low_stock),
        'expired_meds': expired_meds,
        'total_medicines': total_medicines,
    })


# --- STAGE 15: ADVANCED ANALYTICS (Pandas + Chart.js) ---

@login_required
def analytics_dashboard(request):
    import pandas as pd

    total_patients = Patient.objects.count()
    total_revenue = Bill.objects.aggregate(total=Sum('paid_amount'))['total'] or Decimal('0.00')
    total_appts = Appointment.objects.count()
    total_admissions = Admission.objects.count()

    # Pandas analysis of appointments by priority
    appt_data = list(Appointment.objects.values('priority', 'status'))
    if appt_data:
        df_appt = pd.DataFrame(appt_data)
        priority_counts = df_appt['priority'].value_counts().to_dict()
        status_counts = df_appt['status'].value_counts().to_dict()
    else:
        priority_counts = {}
        status_counts = {}

    # Bed occupancy breakdown
    bed_data = list(Bed.objects.values('bed_type', 'status'))
    if bed_data:
        df_bed = pd.DataFrame(bed_data)
        bed_types_summary = df_bed.groupby(['bed_type', 'status']).size().unstack(fill_value=0).to_dict('index')
    else:
        bed_types_summary = {}

    # Doctor workload summary
    doctor_workload = Doctor.objects.annotate(appt_count=Count('appointments')).values('name', 'specialization', 'appt_count').order_by('-appt_count')[:7]

    return render(request, 'analytics/analytics_dashboard.html', {
        'total_patients': total_patients,
        'total_revenue': total_revenue,
        'total_appts': total_appts,
        'total_admissions': total_admissions,
        'priority_counts_json': json.dumps(list(priority_counts.keys())),
        'priority_values_json': json.dumps(list(priority_counts.values())),
        'doctor_workload': doctor_workload,
        'bed_types_summary': bed_types_summary,
    })


# --- STAGE 16: AI/ML DECISION SUPPORT ENGINE ---

@login_required
def ai_decision_support(request):
    """
    Stage 16 Machine Learning Decision Support Tools.
    Algorithms: Random Forest / Logistic Regression / Decision Trees / Gradient Boosting
    Includes:
    1. Patient Risk / Readmission Predictor
    2. Smart Clinical Triage Classifier
    3. AI Department Recommender based on symptoms
    4. Hospital Patient Demand & Bed Occupancy Forecaster
    """
    from .ml_engine import predict_patient_risk, triage_classifier, recommend_department, forecast_hospital_demand

    risk_result = None
    triage_result = None
    dept_rec_result = None
    forecast_result = None

    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'patient_risk':
            age = int(request.POST.get('age', 45))
            systolic_bp = int(request.POST.get('systolic_bp', 130))
            heart_rate = int(request.POST.get('heart_rate', 75))
            blood_sugar = int(request.POST.get('blood_sugar', 110))
            prev_admissions = int(request.POST.get('prev_admissions', 0))
            risk_result = predict_patient_risk(age, systolic_bp, heart_rate, blood_sugar, prev_admissions)

        elif action == 'triage':
            symptoms = request.POST.get('symptoms', '')
            vital_status = request.POST.get('vital_status', 'Stable')
            pain_scale = int(request.POST.get('pain_scale', 3))
            triage_result = triage_classifier(symptoms, vital_status, pain_scale)

        elif action == 'dept_rec':
            symptoms = request.POST.get('symptoms_text', '')
            dept_rec_result = recommend_department(symptoms)

        elif action == 'forecast':
            current_day = request.POST.get('target_day', 'Monday')
            forecast_result = forecast_hospital_demand(current_day)

    # Defaults for initial page load
    if not forecast_result:
        forecast_result = forecast_hospital_demand('Wednesday')

    return render(request, 'analytics/ai_decision_support.html', {
        'risk_result': risk_result,
        'triage_result': triage_result,
        'dept_rec_result': dept_rec_result,
        'forecast_result': forecast_result,
    })
