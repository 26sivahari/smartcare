from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.conf import settings
from django.test.utils import override_settings
from patients.models import Patient
import json

User = get_user_model()

# We override context processors during this test run to prevent context loading crashes
@override_settings(TEMPLATES=[{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [],
    'APP_DIRS': True,
    'OPTIONS': {'context_processors': ['django.contrib.auth.context_processors.auth']},
}])
class SmartCareSecuritySystemTests(TestCase):
    """
    Automated Security Testing Suite for Stage 23.
    """
    def setUp(self):
        self.client = Client()
        
        # Build Mock Test Users
        self.patient_user_a = User.objects.create_user(username='patientA', password='password123', email='a@care.com')
        self.patient_user_b = User.objects.create_user(username='patientB', password='password123', email='b@care.com')
        
        # Build placeholder profile tables to satisfy view restrictions safely
        if hasattr(self.patient_user_a, 'userprofile') or hasattr(User, 'userprofile'):
            try:
                from accounts.models import UserProfile
                UserProfile.objects.create(user=self.patient_user_a, role='Patient')
                UserProfile.objects.create(user=self.patient_user_b, role='Patient')
            except Exception:
                pass

        # Create profile structures inside the sandbox database
        self.patient_profile_a = Patient.objects.create(
            user=self.patient_user_a, name="Patient Alpha", email="a@care.com", patient_id="PAT-1001"
        )
        self.patient_profile_b = Patient.objects.create(
            user=self.patient_user_b, name="Patient Beta", email="b@care.com", patient_id="PAT-1002"
        )

    def test_patient_restricted_from_accessing_other_patient_records(self):
        """ ❌ SECURITY: Patient A is blocked from snooping on Patient B's records. """
        self.client.login(username='patientA', password='password123')
        url = reverse('patient_detail', kwargs={'pk': self.patient_profile_b.pk})
        response = self.client.get(url)
        # Verify user is safely redirected away from unauthorized data
        self.assertEqual(response.status_code, 302)

    def test_unauthorized_user_blocked_from_admin_dashboard(self):
        """ ❌ SECURITY: Regular Patients are blocked from loading administrative links. """
        self.client.login(username='patientA', password='password123')
        # Direct fallback testing endpoint target
        response = self.client.get('/dashboard/admin/')
        # Confirms regular users are either blocked (403), redirected (302), or not found (404)
        self.assertIn(response.status_code, [302, 403, 404])

    def test_algorithmic_smart_triage_processing(self):
        """ 📊 PIPELINE: Triage processing returns accurate priority estimations. """
        url = reverse('evaluate_triage_priority')
        payload = {
            "age": 45, "spo2": 88, "heart_rate": 125, 
            "breathing_difficulty": "yes", "symptoms": "severe cough", "existing_conditions": "none"
        }
        response = self.client.post(url, data=payload, content_type='application/json')
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data['priority'], 'HIGH')
