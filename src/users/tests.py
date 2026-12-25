"""╨в╨╡╤Б╤В╤Л ╨┐╤А╨╕╨╗╨╛╨╢╨╡╨╜╨╕╤П users."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AuthenticationTests(TestCase):
    """╨С╨░╨╖╨╛╨▓╤Л╨╡ ╤Б╤Ж╨╡╨╜╨░╤А╨╕╨╕ ╨▓╤Е╨╛╨┤╨░ ╨╕ ╨┐╤А╨╛╤Д╨╕╨╗╤П."""

    @classmethod
    def setUpTestData(cls):
        cls.password = 'test-pass-12345'
        cls.user = User.objects.create_user(
            email='user@example.com',
            password=cls.password,
            is_active=True,
        )

    def test_login_page_renders(self):
        response = self.client.get(reverse('profile_login'))
        self.assertEqual(response.status_code, 200)

    def test_signup_page_renders(self):
        response = self.client.get(reverse('profile_signup'))
        self.assertEqual(response.status_code, 200)

    def test_authenticated_user_opens_profile(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)
