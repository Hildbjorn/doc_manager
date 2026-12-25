"""Тесты приложения home."""

from django.conf import settings
from django.test import TestCase
from django.urls import reverse


class HomePageTests(TestCase):
    """Главная страница доступна анонимному пользователю."""

    def test_index_page_renders(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="hero"')

    def test_landing_sections_render(self):
        """На лендинге есть ключевые разделы продукта."""
        response = self.client.get(reverse('index'))

        section_ids = (
            'problems',
            'features',
            'how',
            'roles',
            'security',
            'scale',
            'faq',
            'start',
        )
        for section_id in section_ids:
            with self.subTest(section=section_id):
                self.assertContains(response, f'id="{section_id}"')

    def test_brand_logo_and_name_render(self):
        """В шапке используется фирменный логотип и название проекта."""
        response = self.client.get(reverse('index'))

        self.assertContains(response, 'img/logo.png')
        self.assertContains(response, settings.SITE_NAME)
