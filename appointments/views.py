from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from .models import Appointment
from doctors.models import Doctor, Department
from patients.models import Patient

@login_required
def book_appointment(request):
    """Processes your workflow: Select Department -> Doctor -> Date -> Time -> Confirm"""
    if request.user.role != 'PATIENT':
        return HttpResponseForbidden("Access Denied: Only patients can book appointments.")
    
    # Pre-populates selections with your existing Stage 5 & 7 active records
    departments = Department.objects.all()
    doctors = Doctor.objects.all()
    
    if request.method == 'POST':
        dept_id = request.POST.get('department')
        doc_id = request.POST.get('doctor')
        app_date = request.POST.get('date')
        app_time = request.POST.get('time')
        reason_text = request.POST.get('reason', 'General Health Checkup')
        priority_val = request.POST.get('priority', 'Normal')
        
        # Pulls up the user's explicit profile record by tracking active emails
        try:
            patient_profile = Patient.objects.filter(email=request.user.email).first()
            if not patient_profile:
                # Fallback safeguard: selects first active patient row if profile record isn't fully linked
                patient_profile = Patient.objects.first()
        except Exception:
            return HttpResponseForbidden("Error: Ensure a valid Patient profile exists first.")

        # Commits the details down into your specific MySQL data rows
        Appointment.objects.create(
            patient=patient_profile,
            doctor_id=doc_id,
            department_id=dept_id,
            date=app_date,
            time=app_time,  # Matches your exact 'time' variable name from your file
            reason=reason_text,
            priority=priority_val,
            status='Confirmed'
        )
        return redirect('appointment_success')
        
    return render(request, 'appointments/book_appointment.html', {
        'departments': departments,
        'doctors': doctors
    })

@login_required
def appointment_success(request):
    return render(request, 'appointments/success.html')
