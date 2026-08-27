import json
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count
import pandas as pd

# 🔄 Importing all matching hospital modules for data collection
from patients.models import Patient, MedicalRecord, Prescription
from doctors.models import Doctor, Department
from beds.models import Bed, Admission
from appointments.models import Appointment
from laboratory.models import LabReport
from accounts.models import AuditLog, Notification

@login_required
def dashboard_redirect(request):
    """Stage 4 — Dynamic Role Redirect Core Logic Engine"""
    try:
        user_role = request.user.userprofile.role
    except Exception:
        user_role = 'Patient'

    if user_role == 'Admin' or request.user.is_superuser:
        return redirect('admin_dashboard')
    elif user_role == 'Doctor':
        return redirect('doctor_dashboard')
    else:
        return redirect('patient_dashboard')


@login_required
def admin_dashboard(request):
    """Stage 15 — Standard Text-Matrix Administration Dashboard panel"""
    if request.user.userprofile.role != 'Admin' and not request.user.is_superuser:
        return HttpResponseForbidden("Access Denied: Admin authorization required.")

    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.count()
    total_beds = Bed.objects.count()
    occupied_beds = Bed.objects.filter(status='Occupied').count()
    available_beds = Bed.objects.filter(status='Available').count()
    
    occupancy_rate = round((occupied_beds / total_beds) * 100) if total_beds > 0 else 0
    today = timezone.now().date()
    appointments_today = Appointment.objects.filter(date=today).count()

    context = {
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'available_beds': available_beds,
        'appointments_today': appointments_today,
        'occupancy_rate': occupancy_rate,
        'occupied_beds': occupied_beds,
        'total_beds': total_beds,
    }
    return render(request, 'admin/admin_dashboard.html', context)


# ➕ ADDED BACK: Missing dashboards to prevent URL routing crashes
@login_required
def patient_dashboard(request):
    """Stage 6 — Patient dashboard fallback stub view"""
    return render(request, 'accounts/patient_dashboard.html')


@login_required
def doctor_dashboard(request):
    """Stage 7 — Doctor dashboard fallback stub view"""
    return render(request, 'doctors/doctor_dashboard.html')


# 🧠 --- STAGE 16: EXECUTIVE HEALTH DATA SCIENCE ANALYTICS HUB ---
@login_required
def hospital_analytics(request):
    """Stage 16 — Advanced Analytics processing values via Pandas & Chart.js"""
    try:
        user_role = request.user.userprofile.role
    except Exception:
        user_role = 'Patient'

    if user_role != 'Admin' and not request.user.is_superuser:
        return HttpResponseForbidden("Access Denied: Advanced clearance required.")

    # 📊 --- 1. PATIENT ANALYTICS COMPONENT ---
    patients = Patient.objects.all().values('created_at', 'date_of_birth', 'gender')
    
    if patients.exists():
        df_p = pd.DataFrame(list(patients))
        
        # Patients Per Day trend mapping calculations
        df_p['date'] = pd.to_datetime(df_p['created_at']).dt.strftime('%Y-%m-%d')
        p_per_day = df_p['date'].value_counts().sort_index().to_dict()
        
        # Patients Per Month calculations
        df_p['month'] = pd.to_datetime(df_p['created_at']).dt.strftime('%B')
        p_per_month = df_p['month'].value_counts().to_dict()
        
        # Age Distribution Series mapping
        df_p['birth_year'] = pd.to_datetime(df_p['date_of_birth']).dt.year
        current_year = timezone.now().year
        df_p['age'] = current_year - df_p['birth_year']
        
        # Segment data points cleanly into distinct demographic categories
        age_bins = pd.cut(df_p['age'], bins=[0, 18, 35, 60, 120], labels=['0-17', '18-34', '35-59', '60+'])
        age_dist = age_bins.value_counts().to_dict()
    else:
        p_per_day, p_per_month, age_dist = {}, {}, {}

    # Department-wise patients count groupings
    dept_stats = Appointment.objects.values('department__name').annotate(count=Count('id'))
    dept_patients = {item['department__name'] or 'General': item['count'] for item in dept_stats}

    # 🏥 --- 2. HOSPITAL OPERATION ANALYTICS COMPONENT ---
    total_beds = Bed.objects.count()
    occupied_beds = Bed.objects.filter(status='Occupied').count()
    
    doc_stats = Appointment.objects.values('doctor__name').annotate(count=Count('id'))
    doc_workload = {item['doctor__name'] or 'Staff Doctor': item['count'] for item in doc_stats}
    
    app_stats = Appointment.objects.values('status').annotate(count=Count('id'))
    app_cancellations = {item['status']: item['count'] for item in app_stats}
    
    lab_stats = LabReport.objects.values('test__name').annotate(count=Count('id'))
    lab_volumes = {item['test__name'] or 'Routine Panel': item['count'] for item in lab_stats}
    
    med_stats = Prescription.objects.values('medicine_name').annotate(count=Count('id'))
    medicine_usage = {item['medicine_name']: item['count'] for item in med_stats}

    context = {
        'p_per_day': json.dumps(p_per_day),
        'p_per_month': json.dumps(p_per_month),
        'dept_patients': json.dumps(dept_patients),
        'age_dist': json.dumps(age_dist),
        'total_beds': total_beds,
        'occupied_beds': occupied_beds,
        'doc_workload': json.dumps(doc_workload),
        'app_cancellations': json.dumps(app_cancellations),
        'lab_volumes': json.dumps(lab_volumes),
        'medicine_usage': json.dumps(medicine_usage),
    }
    return render(request, 'admin/analytics_dashboard.html', context)
