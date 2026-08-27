"""
SmartCare Demo Data Seeder (Stage 20)
Populates realistic hospital demo data across all 6 roles, departments,
doctors, patients, appointments, medical records, medicines, lab tests,
beds, admissions, and billing invoices.
"""

import os
import django
import datetime
from decimal import Decimal
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartcare.settings')
django.setup()

from django.contrib.auth.models import User
from accounts.models import UserProfile, Notification, AuditLog
from doctors.models import Department, Doctor, DoctorSchedule
from patients.models import Patient, MedicalRecord
from appointments.models import Appointment
from pharmacy.models import Medicine, Prescription, PrescriptionItem
from laboratory.models import LabTest, LabReport
from beds.models import Bed, Admission
from billing.models import Bill, BillItem, Payment

def create_users():
    print("Creating role accounts...")
    users_data = [
        ('admin', 'admin123', 'System', 'Administrator', 'admin@smartcare.org', 'Admin', '+91 98765 00000'),
        ('dr_sharma', 'doctor123', 'Rajesh', 'Sharma', 'dr.sharma@smartcare.org', 'Doctor', '+91 98765 11111'),
        ('dr_ananya', 'doctor123', 'Ananya', 'Iyer', 'dr.ananya@smartcare.org', 'Doctor', '+91 98765 22222'),
        ('dr_vikram', 'doctor123', 'Vikram', 'Patel', 'dr.vikram@smartcare.org', 'Doctor', '+91 98765 33333'),
        ('patient1', 'patient123', 'Rahul', 'Verma', 'rahul.verma@example.com', 'Patient', '+91 98765 44444'),
        ('patient2', 'patient123', 'Priya', 'Nair', 'priya.nair@example.com', 'Patient', '+91 98765 55555'),
        ('receptionist1', 'recept123', 'Sneha', 'Kulkarni', 'sneha.desk@smartcare.org', 'Receptionist', '+91 98765 66666'),
        ('labtech1', 'lab123', 'Amit', 'Roy', 'amit.lab@smartcare.org', 'Lab Staff', '+91 98765 77777'),
        ('pharmacist1', 'pharma123', 'Deepak', 'Rao', 'deepak.pharma@smartcare.org', 'Pharmacist', '+91 98765 88888'),
    ]

    created_users = {}
    for username, pwd, fname, lname, email, role, phone in users_data:
        user, created = User.objects.get_or_create(username=username, defaults={'email': email, 'first_name': fname, 'last_name': lname})
        if created or not user.has_usable_password():
            user.set_password(pwd)
            if role == 'Admin':
                user.is_staff = True
                user.is_superuser = True
            user.save()

        profile, _ = UserProfile.objects.get_or_create(user=user)
        profile.role = role
        profile.phone = phone
        profile.save()
        created_users[username] = user

    return created_users


def create_departments_and_doctors(users):
    print("Creating departments and doctors...")
    depts = [
        ('Cardiology', 'Comprehensive cardiovascular diagnostics, interventional cardiology, and heart surgery.', 'fa-heartbeat'),
        ('Neurology & Neurosurgery', 'Advanced neurological care, stroke management, and spinal treatments.', 'fa-brain'),
        ('Orthopedics & Joint Replacement', 'Musculoskeletal disorders, arthroscopy, joint replacement, and sports medicine.', 'fa-bone'),
        ('Pediatrics & Neonatology', 'Comprehensive infant, child, and adolescent healthcare & immunization.', 'fa-baby'),
        ('Dermatology', 'Clinical dermatology, skin disorders, allergy testing, and cosmetic care.', 'fa-hand-dots'),
        ('General Medicine & Diabetology', 'Primary care, chronic disease management, and internal medicine.', 'fa-stethoscope'),
        ('Gastroenterology', 'Digestive health, endoscopy, liver disorders, and therapeutic GI care.', 'fa-virus'),
    ]

    dept_objs = {}
    for name, desc, icon in depts:
        d, _ = Department.objects.get_or_create(name=name, defaults={'description': desc, 'icon': icon})
        dept_objs[name] = d

    docs_data = [
        (users['dr_sharma'], 'DOC-101', 'Rajesh Sharma', 'Cardiology', 'Senior Interventional Cardiologist', 'MBBS, MD, DM (Cardiology)', '+91 98765 11111', 'dr.sharma@smartcare.org', 16, Decimal('800.00'), 'Mon - Fri (09:00 AM - 04:00 PM)', 'Room 201, 2nd Floor'),
        (users['dr_ananya'], 'DOC-102', 'Ananya Iyer', 'Neurology & Neurosurgery', 'Consultant Neurologist & Stroke Specialist', 'MBBS, MD, DNB (Neurology)', '+91 98765 22222', 'dr.ananya@smartcare.org', 12, Decimal('750.00'), 'Mon - Sat (10:00 AM - 05:00 PM)', 'Room 205, 2nd Floor'),
        (users['dr_vikram'], 'DOC-103', 'Vikram Patel', 'Orthopedics & Joint Replacement', 'Chief Orthopedic & Trauma Surgeon', 'MBBS, MS (Ortho), M.Ch', '+91 98765 33333', 'dr.vikram@smartcare.org', 18, Decimal('900.00'), 'Tue - Sun (08:30 AM - 03:30 PM)', 'Room 104, 1st Floor'),
    ]

    doc_objs = {}
    for u, code, name, dept_name, spec, qual, phone, email, exp, fee, avail, room in docs_data:
        doc, _ = Doctor.objects.get_or_create(
            doctor_code=code,
            defaults={
                'user': u,
                'name': name,
                'department': dept_objs[dept_name],
                'specialization': spec,
                'qualification': qual,
                'phone': phone,
                'email': email,
                'experience': exp,
                'consultation_fee': fee,
                'availability': avail,
                'room_number': room,
                'bio': f"Distinguished {spec} with {exp} years of clinical experience in advanced tertiary hospital care."
            }
        )
        doc_objs[code] = doc

    return dept_objs, doc_objs


def create_patients(users):
    print("Creating patient records...")
    patients_data = [
        ('PAT-1001', users['patient1'], 'Rahul Verma', datetime.date(1988, 5, 14), 'Male', '+91 98765 44444', 'rahul.verma@example.com', 'Flat 402, Green Glen Layout, Bellandur, Bengaluru', 'B+', 'Penicillin', 'Meera Verma (Spouse)', '+91 98765 44445'),
        ('PAT-1002', users['patient2'], 'Priya Nair', datetime.date(1994, 9, 23), 'Female', '+91 98765 55555', 'priya.nair@example.com', 'Villa 12, Palm Meadows, Whitefield, Bengaluru', 'O+', 'None Known', 'Suresh Nair (Father)', '+91 98765 55556'),
        ('PAT-1003', None, 'Kavita Sundaram', datetime.date(1976, 3, 11), 'Female', '+91 98765 88801', 'kavita.s@example.com', '34, 4th Main, Indiranagar, Bengaluru', 'A+', 'Dust, Sulfa Drugs', 'Ramesh Sundaram (Husband)', '+91 98765 88802'),
        ('PAT-1004', None, 'Arun Joseph', datetime.date(1965, 11, 30), 'Male', '+91 98765 88803', 'arun.j@example.com', '78, Koramangala 3rd Block, Bengaluru', 'AB+', 'Aspirin', 'Rita Joseph (Wife)', '+91 98765 88804'),
    ]

    patient_objs = {}
    for pid, u, name, dob, gender, phone, email, addr, blood, allergies, em_name, em_phone in patients_data:
        p, _ = Patient.objects.get_or_create(
            patient_id=pid,
            defaults={
                'user': u,
                'name': name,
                'date_of_birth': dob,
                'gender': gender,
                'phone': phone,
                'email': email,
                'address': addr,
                'blood_group': blood,
                'allergies': allergies,
                'emergency_contact': em_name,
                'emergency_phone': em_phone,
            }
        )
        patient_objs[pid] = p

    return patient_objs


def create_clinical_data(docs, patients):
    print("Creating appointments, EHR records, medicines, labs, beds, and billing...")
    today = timezone.now().date()
    p1 = patients['PAT-1001']
    p2 = patients['PAT-1002']
    p3 = patients['PAT-1003']
    p4 = patients['PAT-1004']

    d1 = docs['DOC-101'] # Cardiologist
    d2 = docs['DOC-102'] # Neurologist
    d3 = docs['DOC-103'] # Orthopedic

    # 1. Appointments
    appts_data = [
        ('APT-1001', p1, d1, today, datetime.time(9, 30), 'Routine cardiac evaluation and resting ECG review.', 'Confirmed', 'Normal'),
        ('APT-1002', p2, d2, today, datetime.time(11, 0), 'Chronic migraine headaches with visual aura.', 'Confirmed', 'High'),
        ('APT-1003', p3, d3, today + datetime.timedelta(days=1), datetime.time(10, 15), 'Right knee joint pain with severe morning stiffness.', 'Pending', 'Normal'),
        ('APT-1004', p4, d1, today, datetime.time(14, 30), 'Follow-up hypertension check and medication refill.', 'Completed', 'Normal'),
    ]

    for code, pat, doc, dt, tm, rsn, stat, prio in appts_data:
        Appointment.objects.get_or_create(
            appointment_number=code,
            defaults={
                'patient': pat,
                'doctor': doc,
                'department': doc.department,
                'date': dt,
                'time': tm,
                'reason': rsn,
                'status': stat,
                'priority': prio,
            }
        )

    # 2. Medical Records (EHR)
    MedicalRecord.objects.get_or_create(
        patient=p1,
        doctor=d1,
        defaults={
            'symptoms': 'Mild palpitation on exertion, occasional shortness of breath when climbing stairs.',
            'blood_pressure': '138/88 mmHg',
            'heart_rate': 78,
            'temperature': Decimal('98.4'),
            'weight': Decimal('74.5'),
            'height': Decimal('174.0'),
            'diagnosis': 'Stage 1 Essential Hypertension with Sinus Tachycardia.',
            'treatment_notes': 'Prescribed Telmisartan 40mg once daily in morning. Low sodium DASH diet recommended.',
            'follow_up_date': today + datetime.timedelta(days=30),
        }
    )

    MedicalRecord.objects.get_or_create(
        patient=p2,
        doctor=d2,
        defaults={
            'symptoms': 'Unilateral throbbing headache, photophobia, nausea episodes lasting 6-8 hours.',
            'blood_pressure': '118/76 mmHg',
            'heart_rate': 72,
            'temperature': Decimal('98.6'),
            'weight': Decimal('58.0'),
            'height': Decimal('165.0'),
            'diagnosis': 'Classic Migraine without aura - Episodic.',
            'treatment_notes': 'Started on Naproxen sodium during acute phase, lifestyle modification for sleep cycle.',
            'follow_up_date': today + datetime.timedelta(days=14),
        }
    )

    # 3. Medicines
    meds = [
        ('MED-1001', 'Telmisartan 40mg', 'Telmisartan', 'Cardiovascular', 'BATCH-8821', 150, 20, Decimal('12.50'), today + datetime.timedelta(days=400), 'Sun Pharma'),
        ('MED-1002', 'Amoxicillin 500mg', 'Amoxicillin', 'Antibiotic', 'BATCH-4412', 12, 25, Decimal('8.00'), today + datetime.timedelta(days=300), 'Cipla'), # Low stock
        ('MED-1003', 'Paracetamol 650mg (Dolo)', 'Paracetamol', 'Analgesic', 'BATCH-9910', 400, 50, Decimal('3.50'), today + datetime.timedelta(days=600), 'Micro Labs'),
        ('MED-1004', 'Metformin 500mg', 'Metformin HCl', 'Antidiabetic', 'BATCH-3321', 200, 30, Decimal('6.00'), today + datetime.timedelta(days=500), 'Torrent Pharma'),
        ('MED-1005', 'Pantoprazole 40mg', 'Pantoprazole', 'Antacid', 'BATCH-1192', 180, 25, Decimal('9.00'), today + datetime.timedelta(days=450), 'Alkem'),
        ('MED-1006', 'Atorvastatin 10mg', 'Atorvastatin', 'Cardiovascular', 'BATCH-7741', 8, 20, Decimal('14.00'), today + datetime.timedelta(days=350), 'Dr. Reddy'), # Low stock
    ]

    med_objs = {}
    for code, name, gen, cat, batch, qty, reorder, price, exp, mfg in meds:
        m, _ = Medicine.objects.get_or_create(
            medicine_code=code,
            defaults={
                'name': name,
                'generic_name': gen,
                'category': cat,
                'batch_number': batch,
                'quantity': qty,
                'reorder_level': reorder,
                'unit_price': price,
                'expiry_date': exp,
                'manufacturer': mfg,
            }
        )
        med_objs[code] = m

    # 4. Prescriptions
    rx1, _ = Prescription.objects.get_or_create(
        prescription_number='RX-1001',
        defaults={
            'patient': p1,
            'doctor': d1,
            'diagnosis': 'Stage 1 Hypertension & Mild Lipid Elevation',
            'general_instructions': 'Take Telmisartan every morning after breakfast. Avoid excess table salt.',
            'status': 'Dispensed',
            'dispensed_date': timezone.now(),
        }
    )
    PrescriptionItem.objects.get_or_create(
        prescription=rx1,
        medicine=med_objs['MED-1001'],
        defaults={'dosage': '40mg', 'frequency': '1-0-0 (Morning)', 'duration': '30 Days', 'quantity': 30, 'instructions': 'After breakfast', 'is_dispensed': True}
    )
    PrescriptionItem.objects.get_or_create(
        prescription=rx1,
        medicine=med_objs['MED-1005'],
        defaults={'dosage': '40mg', 'frequency': '1-0-0 (Empty Stomach)', 'duration': '15 Days', 'quantity': 15, 'instructions': 'Before food', 'is_dispensed': True}
    )

    rx2, _ = Prescription.objects.get_or_create(
        prescription_number='RX-1002',
        defaults={
            'patient': p2,
            'doctor': d2,
            'diagnosis': 'Acute Migraine Cephalea',
            'general_instructions': 'Adequate hydration and avoid loud audio-visual triggers.',
            'status': 'Pending',
        }
    )
    PrescriptionItem.objects.get_or_create(
        prescription=rx2,
        medicine=med_objs['MED-1003'],
        defaults={'dosage': '650mg', 'frequency': 'SOS / As needed', 'duration': '5 Days', 'quantity': 10, 'instructions': 'Take with warm water'}
    )

    # 5. Diagnostic Lab Tests & Reports
    lab_tests_data = [
        ('LAB-101', 'Complete Blood Count (CBC with ESR)', 'Hematology', 'Blood', Decimal('450.00'), '13.5 - 17.5 g/dL (Hb)', 'g/dL', 'Comprehensive analysis of RBC, WBC, platelets, and ESR.'),
        ('LAB-102', 'Comprehensive Lipid Profile Panel', 'Biochemistry', 'Blood', Decimal('750.00'), 'Total < 200 mg/dL, LDL < 100', 'mg/dL', 'Total cholesterol, HDL, LDL, VLDL, and triglycerides.'),
        ('LAB-103', 'Fasting Blood Glucose (FBG) + HbA1c', 'Biochemistry', 'Blood', Decimal('500.00'), '70 - 99 mg/dL (FBG)', 'mg/dL', 'Assessment of glycaemic control over 3-month cycle.'),
        ('LAB-104', 'Digital Chest X-Ray PA View', 'Radiology', 'X-Ray Scan', Decimal('600.00'), 'Normal bronchovascular markings', 'N/A', 'High resolution radiograph of chest cavity and lungs.'),
    ]

    test_objs = {}
    for code, name, cat, sample, price, norm, unit, desc in lab_tests_data:
        t, _ = LabTest.objects.get_or_create(
            test_code=code,
            defaults={
                'name': name,
                'category': cat,
                'sample_type': sample,
                'price': price,
                'normal_range': norm,
                'unit': unit,
                'description': desc,
            }
        )
        test_objs[code] = t

    LabReport.objects.get_or_create(
        report_number='REP-1001',
        defaults={
            'patient': p1,
            'doctor': d1,
            'test': test_objs['LAB-102'],
            'status': 'Completed',
            'result_value': 'Total: 215, LDL: 135, HDL: 44',
            'is_normal': False,
            'technician_remarks': 'Borderline hypercholesterolemia observed. Dietary lifestyle advice recommended.',
            'completed_at': timezone.now(),
        }
    )

    LabReport.objects.get_or_create(
        report_number='REP-1002',
        defaults={
            'patient': p2,
            'doctor': d2,
            'test': test_objs['LAB-101'],
            'status': 'Requested',
        }
    )

    # 6. Beds & Wards
    beds_data = [
        ('ICU-01', 'ICU', 'Critical Care Unit', '2nd Floor', Decimal('4500.00'), 'Occupied', 'Equipped with Hamilton Ventilator, Mindray Multi-para monitor.'),
        ('ICU-02', 'ICU', 'Critical Care Unit', '2nd Floor', Decimal('4500.00'), 'Available', 'Invasive arterial line and syringe pump equipped.'),
        ('PVT-101', 'Private', 'Executive Deluxe Suite', '3rd Floor', Decimal('2800.00'), 'Available', 'Private washroom, attendant sofa-cum-bed, TV, refrigerator.'),
        ('GEN-201', 'General', 'Male Medical Ward', '1st Floor', Decimal('900.00'), 'Occupied', 'Centrally oxygenated cubicle.'),
        ('GEN-202', 'General', 'Male Medical Ward', '1st Floor', Decimal('900.00'), 'Available', 'Clean bed linen, IV stand ready.'),
        ('EMG-01', 'Emergency', 'Trauma Resuscitation', 'Ground Floor', Decimal('1500.00'), 'Available', 'Crash cart proximity.'),
        ('CCU-01', 'CCU', 'Coronary Care Unit', '2nd Floor', Decimal('3800.00'), 'Maintenance', 'Sanitization and telemetry calibration in progress.'),
    ]

    bed_objs = {}
    for code, btype, ward, floor, rate, stat, desc in beds_data:
        b, _ = Bed.objects.get_or_create(
            bed_number=code,
            defaults={
                'bed_type': btype,
                'ward': ward,
                'floor': floor,
                'daily_charge': rate,
                'status': stat,
                'description': desc,
            }
        )
        bed_objs[code] = b

    # Inpatient Admissions
    adm1, _ = Admission.objects.get_or_create(
        admission_number='ADM-1001',
        defaults={
            'patient': p4,
            'bed': bed_objs['GEN-201'],
            'doctor': d1,
            'admission_date': timezone.now() - datetime.timedelta(days=3),
            'reason': 'Acute exacerbation of hypertensive encephalopathy requiring IV infusion.',
            'status': 'Admitted',
        }
    )

    # 7. Billing Invoices
    bill1, _ = Bill.objects.get_or_create(
        invoice_number='INV-1001',
        defaults={
            'patient': p1,
            'consultation_charges': Decimal('800.00'),
            'lab_charges': Decimal('750.00'),
            'pharmacy_charges': Decimal('510.00'),
            'bed_charges': Decimal('0.00'),
            'other_charges': Decimal('50.00'),
            'discount': Decimal('100.00'),
            'tax_percentage': Decimal('5.00'),
            'total_amount': Decimal('2110.50'),
            'paid_amount': Decimal('2110.50'),
            'payment_status': 'Paid',
            'payment_method': 'UPI',
            'notes': 'Outpatient comprehensive cardiac checkup and lab invoice.',
        }
    )
    Payment.objects.get_or_create(
        bill=bill1,
        defaults={'amount': Decimal('2110.50'), 'payment_method': 'UPI', 'transaction_id': 'UPI-994821038'}
    )

    bill2, _ = Bill.objects.get_or_create(
        invoice_number='INV-1002',
        defaults={
            'patient': p2,
            'consultation_charges': Decimal('750.00'),
            'lab_charges': Decimal('450.00'),
            'pharmacy_charges': Decimal('35.00'),
            'bed_charges': Decimal('0.00'),
            'other_charges': Decimal('0.00'),
            'discount': Decimal('0.00'),
            'tax_percentage': Decimal('5.00'),
            'total_amount': Decimal('1296.75'),
            'paid_amount': Decimal('0.00'),
            'payment_status': 'Unpaid',
            'payment_method': 'Card',
            'notes': 'Consultation and lab order invoice.',
        }
    )

    print("Demo dataset seeded successfully!")

if __name__ == '__main__':
    users = create_users()
    depts, docs = create_departments_and_doctors(users)
    patients = create_patients(users)
    create_clinical_data(docs, patients)
    print("\n[SUCCESS] SMARTCARE DATABASE SUCCESSFULLY INITIALIZED WITH DEMO DATA!")
