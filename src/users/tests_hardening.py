"""Тесты защиты: XSS, регистр e-mail, уникальность и массовое удаление."""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.template.loader import render_to_string
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

User = get_user_model()


class EmailIdentityTests(TestCase):
    """E-mail и псевдоним должны быть уникальны без учёта регистра."""

    def test_email_is_normalized_on_create(self):
        user = User.objects.create_user(
            'Ivan@Mail.RU',
            'test-pass-12345',
            is_active=True,
        )
        self.assertEqual(user.email, 'ivan@mail.ru')

    def test_login_is_case_insensitive(self):
        User.objects.create_user(
            'Ivan@Mail.ru',
            'test-pass-12345',
            is_active=True,
        )
        response = self.client.post(
            reverse('profile_login'),
            {'username': 'ivan@mail.RU', 'password': 'test-pass-12345'},
        )
        self.assertEqual(response.status_code, 302)

    def test_duplicate_email_in_other_case_is_rejected(self):
        User.objects.create_user('ivan@mail.ru', 'test-pass-12345')
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user('IVAN@MAIL.RU', 'test-pass-12345')

    def test_same_local_part_gets_unique_nic_name(self):
        first = User.objects.create_user('ivan@a.ru', 'test-pass-12345')
        second = User.objects.create_user('ivan@b.ru', 'test-pass-12345')
        self.assertEqual(first.nic_name, 'IVAN')
        self.assertEqual(second.nic_name, 'IVAN_001')

    def test_duplicate_nic_name_in_other_case_is_rejected(self):
        User.objects.create_user('ivan@a.ru', 'test-pass-12345')
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user(
                'other@b.ru',
                'test-pass-12345',
                nic_name='ivan',
            )


class StoredXssTests(TestCase):
    """Пользовательские данные не должны исполняться как HTML."""

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser(
            'admin@example.com',
            'test-pass-12345',
        )
        cls.member = User.objects.create_user(
            'member@example.com',
            'test-pass-12345',
            is_active=True,
        )
        cls.member.company = '<script>alert(1)</script>'
        cls.member.save()

    def test_company_is_escaped_in_user_list(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse('all_users'))
        self.assertContains(response, '&lt;SCRIPT&gt;ALERT(1)&lt;/SCRIPT&gt;')
        self.assertNotContains(response, '<script>alert(1)</script>')

    def test_message_is_escaped(self):
        class FakeMessage(str):
            tags = 'error'

        html = render_to_string(
            'layout/components/messages.html',
            {'messages': [FakeMessage('<script>alert(1)</script>')]},
        )
        self.assertNotIn('<script>', html)
        self.assertIn('&lt;script&gt;', html)


class InactiveUsersCleanupTests(TestCase):
    """Массовое удаление не должно стирать свежие заявки."""

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser(
            'admin@example.com',
            'test-pass-12345',
        )

    def test_recent_pending_user_is_kept(self):
        pending = User.objects.create_user(
            'pending@example.com',
            'test-pass-12345',
        )
        self.client.force_login(self.admin)
        response = self.client.post(reverse('delete_inactive_profiles'))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(pk=pending.pk).exists())

    def test_confirmation_modal_renders_for_superuser(self):
        self.client.force_login(self.admin)
        response = self.client.get(
            reverse('delete_inactive_profiles_confirmation')
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Удаление неактивных профилей')

    def test_expired_inactive_user_is_deleted(self):
        old_user = User.objects.create_user(
            'old@example.com',
            'test-pass-12345',
        )
        User.objects.filter(pk=old_user.pk).update(
            date_joined=timezone.now() - timedelta(days=30)
        )
        self.client.force_login(self.admin)
        response = self.client.post(reverse('delete_inactive_profiles'))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(User.objects.filter(pk=old_user.pk).exists())


class AccessTests(TestCase):
    """Защищённые страницы не должны отдавать данные анониму."""

    def test_profile_delete_confirmation_requires_login(self):
        response = self.client.get(reverse('profile_delete_confirmation'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('profile_login'), response['Location'])

    def test_email_change_requires_new_confirmation(self):
        user = User.objects.create_user(
            'old@example.com',
            'test-pass-12345',
            is_active=True,
        )
        self.client.force_login(user)
        response = self.client.post(
            reverse('profile'),
            {
                'email': 'new@example.com',
                'agreement': 'on',
            },
        )
        self.assertEqual(response.status_code, 302)
        user.refresh_from_db()
        self.assertFalse(user.is_active)
        self.assertEqual(user.email, 'new@example.com')
