"""Тесты API."""

from django.contrib.auth import get_user_model
from django.test import TestCase

User = get_user_model()


class ApiTests(TestCase):
    """Проверки эндпоинтов /api/."""

    def test_health_is_public(self):
        response = self.client.get('/api/health/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'ok')

    def test_me_requires_authentication(self):
        response = self.client.get('/api/me/')
        self.assertIn(response.status_code, (401, 403))

    def test_me_returns_current_profile(self):
        user = User.objects.create_user(
            email='api@example.com',
            password='test-pass-12345',
            is_active=True,
        )
        self.client.force_login(user)
        response = self.client.get('/api/me/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['email'], 'api@example.com')
