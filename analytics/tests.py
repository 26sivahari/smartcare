from django.test import TestCase
from analytics.ml_engine import predict_patient_risk, triage_classifier, recommend_department
from chatbot.bot_engine import process_chat_message

class AIMLTestCase(TestCase):
    def test_risk_predictor(self):
        result = predict_patient_risk(age=65, systolic_bp=165, heart_rate=95, blood_sugar=190, prev_admissions=3)
        self.assertIn('level', result)
        self.assertIn('confidence', result)
        self.assertIn('Random Forest', result['algorithm'])

    def test_triage_classifier(self):
        result = triage_classifier('severe crushing retrosternal chest pain', 'Unstable', 9)
        self.assertEqual(result['level'], 1)
        self.assertEqual(result['wait_time'], '0 minutes (Immediate)')

    def test_department_recommender(self):
        result = recommend_department('severe knee joint pain and bone stiffness')
        self.assertEqual(result['department'], 'Orthopedics')

    def test_chatbot_engine(self):
        intent, reply = process_chat_message('emergency heart attack ambulance')
        self.assertEqual(intent, 'emergency')
        self.assertIn('2444-9999', reply)
