"""
SmartCare AI Assistant Knowledge Base & Natural Language Intent Engine (Stage 17)
Answers patient & visitor inquiries regarding hospital services, appointments, doctors, and departments.
"""

from doctors.models import Doctor, Department
from beds.models import Bed

def process_chat_message(user_message, user=None):
    msg = user_message.lower().strip()

    # 1. Emergency / Critical Help
    if any(k in msg for k in ['emergency', 'ambulance', 'urgent help', 'heart attack', 'accident', 'bleeding', 'oxygen']):
        intent = 'emergency'
        response = (
            "🚨 <strong>EMERGENCY SERVICES (24x7)</strong><br>"
            "Please call our immediate trauma helpline: <strong>(080) 2444-9999</strong> or <strong>108</strong>.<br>"
            "Our Emergency & Trauma Ward is open 24 hours at <em>Block A, Ground Floor</em>."
        )

    # 2. Doctor Inquiries
    elif any(k in msg for k in ['doctor', 'cardiologist', 'neurologist', 'specialist', 'physician', 'orthopedic', 'pediatrician']):
        intent = 'doctor_info'
        doctors = Doctor.objects.filter(is_active=True)[:4]
        doc_list = "".join([f"<li><strong>Dr. {d.name}</strong> ({d.specialization}) - {d.department.name|default:'General'} - Fee: Rs. {d.consultation_fee}</li>" for d in doctors])
        response = (
            f"🏥 <strong>Available Doctors & Specialists:</strong><br>"
            f"<ul class='mb-1 ps-3'>{doc_list}</ul>"
            f"You can view complete profiles or book via the <a href='/doctors/' class='text-primary fw-bold'>Doctors Directory</a>."
        )

    # 3. Appointment Booking Guidance
    elif any(k in msg for k in ['book appointment', 'schedule appointment', 'book a doctor', 'consultation booking', 'how to book']):
        intent = 'appointment_booking'
        response = (
            "📅 <strong>How to Book an Appointment:</strong><br>"
            "1. Visit our <a href='/appointments/book/' class='text-primary fw-bold'>Book Appointment Page</a>.<br>"
            "2. Select your required Department and Specialist Doctor.<br>"
            "3. Choose your preferred Date and Time Slot.<br>"
            "4. Enter your symptoms and click <em>'Confirm Appointment Booking'</em>."
        )

    # 4. Bed & Ward Inquiries
    elif any(k in msg for k in ['bed', 'icu', 'ward', 'admit', 'admission', 'private room']):
        intent = 'bed_info'
        total = Bed.objects.count()
        avail = Bed.objects.filter(status='Available').count()
        response = (
            f"🛏️ <strong>Inpatient Beds & Ward Capacity:</strong><br>"
            f"Current Availability: <strong>{avail} of {total} Beds Vacant</strong>.<br>"
            f"We offer Intensive Care Units (ICU), Deluxe Private Suites, Semi-Private Rooms, and General Wards. "
            f"For inpatient admission, please visit the Front Desk or review the <a href='/beds/' class='text-primary fw-bold'>Bed Manager</a>."
        )

    # 5. Laboratory & Diagnostic Tests
    elif any(k in msg for k in ['lab', 'blood test', 'diagnostic', 'x-ray', 'ct scan', 'mri', 'report']):
        intent = 'lab_info'
        response = (
            "🧪 <strong>Diagnostic Laboratory Services:</strong><br>"
            "Our NABL-accredited central pathology lab operates 24x7 for blood tests, biochemistry panels, and imaging. "
            "Reports are verified digitally and can be downloaded under <a href='/laboratory/reports/' class='text-primary fw-bold'>Lab Reports</a>."
        )

    # 6. Pharmacy & Medicines
    elif any(k in msg for k in ['pharmacy', 'medicine', 'prescription', 'dispense', 'drug']):
        intent = 'pharmacy_info'
        response = (
            "💊 <strong>Hospital Pharmacy Services:</strong><br>"
            "The 24-hour outpatient & inpatient pharmacy is located at Ground Floor, Block B. "
            "You can track and view your active electronic prescriptions under <a href='/pharmacy/prescriptions/' class='text-primary fw-bold'>My Prescriptions</a>."
        )

    # 7. Visiting Hours & Location
    elif any(k in msg for k in ['timing', 'hours', 'visiting', 'location', 'address', 'where']):
        intent = 'hospital_info'
        response = (
            "📍 <strong>Hospital Location & Visiting Timings:</strong><br>"
            "<strong>Address:</strong> SmartCare Healthcare Boulevard, Main Medical Complex.<br>"
            "<strong>OPD Timings:</strong> Mon - Sat: 08:00 AM - 08:00 PM<br>"
            "<strong>Visiting Hours:</strong> 04:00 PM - 07:00 PM Daily<br>"
            "<strong>Emergency & Trauma:</strong> 24 Hours Open."
        )

    # 8. Greetings & General Help
    elif any(k in msg for k in ['hi', 'hello', 'hey', 'good morning', 'good afternoon', 'help']):
        intent = 'greeting'
        response = (
            "Hello! 👋 Welcome to SmartCare Healthcare Assistant. "
            "I can assist you with finding doctors, scheduling appointments, checking bed vacancy, lab tests, and hospital timings. What would you like to know?"
        )

    else:
        intent = 'general_faq'
        response = (
            "Thank you for contacting SmartCare! 😊 I can help you with:<br>"
            "• Finding specialist doctors & consultation fees<br>"
            "• Booking and managing doctor appointments<br>"
            "• Checking ICU and ward bed availability<br>"
            "• Laboratory diagnostic test information & pharmacy stock<br>"
            "How may I assist your healthcare needs today?"
        )

    return intent, response
