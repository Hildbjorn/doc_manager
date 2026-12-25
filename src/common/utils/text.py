"""
Утилиты для обработки текста и строк.
"""

import re
from typing import Any
from uuid import uuid4

import pytils
from django.utils.html import escape
from django.utils.text import slugify


class TextUtils:
    """Утилиты для обработки строк."""

    @staticmethod
    def replace_newlines(value: str | None) -> str:
        """Экранирует HTML и заменяет переносы строк на теги <br />."""
        if value is None:
            return ''
        if not isinstance(value, str):
            value = str(value)
        return escape(value).replace('\n', '<br />')

    @staticmethod
    def format_number(number: float, decimal_places: int = 2) -> str:
        """Форматирует число с разделителями тысяч."""
        try:
            formatted = f'{number:,.{decimal_places}f}'
            return formatted.replace(',', ' ').replace('.', ',')
        except (ValueError, TypeError):
            return str(number)

    @staticmethod
    def format_integer(number: float) -> str:
        """Форматирует целое число с разделителями тысяч."""
        try:
            formatted = f'{int(round(number)):,}'
            return formatted.replace(',', ' ')
        except (ValueError, TypeError):
            return str(number)

    @staticmethod
    def pluralize_russian(
        number: int,
        singular: str,
        dual: str,
        plural: str,
    ) -> tuple[int, str]:
        """Склоняет слово по числительному."""
        if number is None or number < 0:
            raise ValueError('Число должно быть положительным.')

        if number % 10 == 1 and number % 100 != 11:
            return number, singular
        if 2 <= number % 10 <= 4 and (number % 100 < 10 or number % 100 >= 20):
            return number, dual
        return number, plural

    @staticmethod
    def generate_slug(instance: Any, slug_field_name: str = 'slug') -> str:
        """Создаёт уникальный slug для объекта модели."""
        try:
            transliterated = pytils.translit.translify(str(instance))
            model_name = slugify(instance.__class__.__name__).lower()
            base_slug = slugify(transliterated)
            slug = f'{model_name}-{base_slug}'

            model_class = instance.__class__
            if hasattr(model_class, 'objects'):
                counter = 1
                original_slug = slug
                while model_class.objects.filter(
                    **{slug_field_name: slug}
                ).exists():
                    slug = f'{original_slug}-{uuid4().hex[:4]}'
                    counter += 1
                    if counter > 10:
                        slug = f'{original_slug}-{uuid4().hex[:8]}'
                        break
            return slug
        except AttributeError as exc:
            raise ValueError(
                "Переданный объект не имеет атрибута 'objects'. "
                'Убедитесь, что это модель Django.'
            ) from exc

    @staticmethod
    def clean_phone(phone_number: str) -> str:
        """Очищает номер телефона от лишних символов."""
        if not phone_number:
            return ''
        return re.sub(r'[^\d+]', '', phone_number)

    @staticmethod
    def normalize_phone_for_whatsapp(phone_number: str) -> str:
        """Нормализует номер телефона для WhatsApp."""
        cleaned = TextUtils.clean_phone(phone_number)
        if not cleaned:
            return ''
        if cleaned.startswith('8'):
            cleaned = '7' + cleaned[1:]
        elif cleaned.startswith('+7'):
            cleaned = '7' + cleaned[2:]
        elif cleaned.startswith('9') and len(cleaned) == 10:
            cleaned = '7' + cleaned
        return cleaned

    @staticmethod
    def truncate_text(text: str, max_length: int, suffix: str = '...') -> str:
        """Обрезает текст до максимальной длины."""
        if not text or len(text) <= max_length:
            return text

        truncated = text[:max_length]
        last_space = truncated.rfind(' ')
        if last_space > max_length * 0.7:
            truncated = truncated[:last_space]

        return truncated.rstrip() + suffix
