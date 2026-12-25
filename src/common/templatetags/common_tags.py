"""
Универсальные шаблонные теги и фильтры.
"""

import json
import re
from typing import Any

from django import template
from django.template.loader import get_template
from django.utils.safestring import mark_safe

from common.utils.text import TextUtils

register = template.Library()


@register.filter
def template_exists(template_name: str) -> bool:
    """Проверяет, существует ли шаблон."""
    try:
        get_template(template_name)
        return True
    except template.TemplateDoesNotExist:
        return False


@register.simple_tag
def verbose_name(instance: Any, field_name: str) -> str:
    """Возвращает verbose_name поля модели."""
    try:
        field = instance._meta.get_field(field_name)
        return str(field.verbose_name)
    except (AttributeError, KeyError):
        return field_name


@register.filter(is_safe=True)
def replace_n(value: str | None) -> str:
    """Экранирует HTML и заменяет переносы строк на теги <br />."""
    return mark_safe(TextUtils.replace_newlines(value))


@register.filter
def format_number(number: float) -> str:
    """Форматирует число с разделителями тысяч и двумя знаками после запятой."""
    return TextUtils.format_number(number, 2)


@register.filter
def format_number_int(number: float) -> str:
    """Форматирует целое число с разделителями тысяч."""
    return TextUtils.format_integer(number)


@register.filter
def ru_pluralize(value, arg):
    """Склоняет существительное по числительному (год, года, лет)."""
    try:
        number = int(value)
    except (TypeError, ValueError):
        return ''
    parts = arg.split(',')
    if len(parts) != 3:
        return ''
    singular, dual, plural = parts
    if number % 10 == 1 and number % 100 != 11:
        return singular
    if 2 <= number % 10 <= 4 and not 12 <= number % 100 <= 14:
        return dual
    return plural


@register.filter
def get_item(dictionary: dict, key: str) -> Any:
    """Возвращает значение из словаря по ключу."""
    return dictionary.get(key) if dictionary else None


@register.filter(is_safe=True)
def replace_comma(value: str) -> str:
    """Заменяет запятую на точку."""
    if value is not None:
        return value.replace(',', '.')
    return ''


@register.filter(is_safe=True)
def js(obj: Any) -> str:
    """Конвертирует объект в JSON-строку, безопасную для вставки в <script>."""
    try:
        payload = json.dumps(obj, default=str)
    except (TypeError, ValueError):
        return 'null'
    payload = (
        payload.replace('&', '\\u0026')
        .replace('<', '\\u003C')
        .replace('>', '\\u003E')
    )
    return mark_safe(payload)


@register.simple_tag()
def my_set(value: Any) -> Any:
    """Возвращает значение, чтобы сохранить его в переменной контекста."""
    return value


@register.filter(name='without_quotes', is_safe=True)
def without_quotes(value: str) -> str:
    """Удаляет кавычки в начале и конце строки."""
    if not value:
        return ''
    value = value.strip()
    if value.startswith('"'):
        value = value[1:]
    if value.endswith('"'):
        value = value[:-1]
    return value


@register.filter(name='format_phone_to_whatsapp', is_safe=True)
def format_phone_to_whatsapp(phone_number: str) -> str:
    """Форматирует номер телефона для WhatsApp."""
    return TextUtils.normalize_phone_for_whatsapp(phone_number)


@register.filter(name='clean_phone', is_safe=True)
def clean_phone(phone_number: str) -> str:
    """Очищает номер телефона от лишних символов."""
    return TextUtils.clean_phone(phone_number)


@register.filter(name='ppx_3')
def add_class_to_p(value: str) -> str:
    """Добавляет класс px-3 к тегам <p>."""
    if not value:
        return ''
    return re.sub(r'<p>', r'<p class="px-3">', value)


@register.filter(name='limb_2')
def add_class_to_li(value: str) -> str:
    """Добавляет класс mb-2 к тегам <li>."""
    if not value:
        return ''
    return re.sub(r'<li>', r'<li class="mb-2">', value)


@register.filter(name='h4mb_3')
def add_class_to_h4(value: str) -> str:
    """Добавляет классы к тегам <h4>."""
    if not value:
        return ''
    return re.sub(r'<h4>', r'<h4 class="fw-bold mb-3">', value)


@register.simple_tag
def query_transform(request, **kwargs) -> str:
    """Обновляет параметры запроса URL."""
    updated = request.GET.copy()
    for key, value in kwargs.items():
        if value is not None:
            updated[key] = value
        else:
            updated.pop(key, None)
    return updated.urlencode()


@register.filter(name='truncate')
def truncate_text(value: str, length: int = 100) -> str:
    """Обрезает текст до указанной длины."""
    return TextUtils.truncate_text(value, length)


@register.filter(name='yesno_ru')
def yesno_ru(value: bool) -> str:
    """Преобразует булево значение в русский текст."""
    if value is None:
        return '—'
    return 'Да' if value else 'Нет'


@register.filter(name='split')
def split_string(value: str, delimiter: str = ',') -> list:
    """Разделяет строку по разделителю."""
    if not value:
        return []
    return [item.strip() for item in value.split(delimiter) if item.strip()]
