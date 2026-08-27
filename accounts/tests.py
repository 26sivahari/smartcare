from django.test import TestCase, Client
from django.contrib.auth.models import User
from accounts.models import UserProfile, AuditLog

class AccountsTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_superuser('admin_test', 'admin@test.com', 'pass123')
        self.profile = UserProfile.objects.create(user=self.admin_user, role='Admin')

    def test_login_and_redirect(self):
        response = self.client.post('/accounts/login/', {
            'username': 'admin_test',
            'password': 'pass123'
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/dashboard/', response.url)

    def test_audit_log_created(self):
        AuditLog.objects.create(
            user=self.admin_user,
            action="Test Security Action",
            module="TestModule"
        )
        self.assertEqual(AuditLog.objects.count(), 1)
