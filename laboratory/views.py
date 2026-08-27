from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.utils import timezone
from .models import LabReport, LabTest
from .forms import LabOrderForm, LabResultEntryForm  # 🔄 FIXED IMPORT NAMES
from accounts.models import AuditLog

@login_required
def request_lab_test(request):
    """Workflow 1: Doctor selects a test from your catalog for a patient"""
    if request.user.role != 'DOCTOR' and request.user.role != 'ADMIN':
        return HttpResponseForbidden("Access Denied: Only clinical staff can request tests.")

    if request.method == 'POST':
        form = LabOrderForm(request.POST)  # 🔄 FIXED FORM NAME
        if form.is_valid():
            report = form.save(commit=False)
            count = LabReport.objects.count() + 1001
            report.report_number = f"REP-{count}"
            report.status = 'Requested'
            report.save()

            AuditLog.objects.create(
                user=request.user,
                action=f"Ordered {report.test.name} for Patient: {report.patient.name}",
                module="Laboratory"
            )
            messages.success(request, f"Lab test #{report.report_number} ordered successfully!")
            return redirect('lab_dashboard')
    else:
        form = LabOrderForm()  # 🔄 FIXED FORM NAME
    return render(request, 'laboratory/request_form.html', {'form': form})

@login_required
def lab_staff_dashboard(request):
    """Workflow 2: Lab staff tracks pending requests and enters updates"""
    pending_reports = LabReport.objects.filter(status__in=['Requested', 'Sample Collected', 'Processing'])
    completed_reports = LabReport.objects.filter(status='Completed / Verified')
    
    return render(request, 'laboratory/staff_dashboard.html', {
        'pending_reports': pending_reports,
        'completed_reports': completed_reports
    })

@login_required
def enter_lab_result(request, pk):
    """Workflow 3: Lab technician logs the final values and remarks"""
    report = get_object_or_404(LabReport, pk=pk)
    
    if request.method == 'POST':
        form = LabResultEntryForm(request.POST, instance=report)  # 🔄 FIXED FORM NAME
        if form.is_valid():
            updated_report = form.save(commit=False)
            updated_report.performed_by = request.user
            updated_report.completed_at = timezone.now()
            updated_report.save()

            AuditLog.objects.create(
                user=request.user,
                action=f"Logged result value for lab report #{report.report_number}",
                module="Laboratory"
            )
            messages.success(request, f"Results for report #{report.report_number} saved successfully!")
            return redirect('lab_dashboard')
    else:
        form = LabResultEntryForm(instance=report)  # 🔄 FIXED FORM NAME
    return render(request, 'laboratory/enter_result.html', {'form': form, 'report': report})

@login_required
def my_lab_reports(request):
    """Workflow 4: Patient safely opens their completed test records"""
    from patients.models import Patient
    try:
        patient = Patient.objects.get(user=request.user)
    except Patient.DoesNotExist:
        patient = Patient.objects.filter(email=request.user.email).first()

    reports = patient.lab_reports.filter(status='Completed / Verified') if patient else []
    return render(request, 'laboratory/my_reports.html', {'reports': reports})
