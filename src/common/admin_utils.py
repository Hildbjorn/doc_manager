"""
Универсальные утилиты для админ-панели Django.
"""

from django.templatetags.static import static
from django.utils import timezone
from django.utils.html import format_html


class AdminImageMixin:
    """Добавляет отображение изображений в списках админ-панели."""

    image_field = 'image'
    default_image = 'img/no_photo.svg'

    def image_tag(self, obj):
        image = getattr(obj, self.image_field, None)
        if image and hasattr(image, 'url'):
            return format_html('<img id="image_tag" src="{}" alt="" />', image.url)
        return format_html(
            '<img id="image_tag" src="{}" alt="" />',
            static(self.default_image),
        )

    image_tag.short_description = 'Изображение'

    def image_thumbnail(self, obj):
        image = getattr(obj, self.image_field, None)
        if image and hasattr(image, 'url'):
            return format_html(
                '<img id="image_thumbnail" src="{}" alt="" />',
                image.url,
            )
        return format_html(
            '<img id="image_thumbnail" src="{}" alt="" />',
            static(self.default_image),
        )

    image_thumbnail.short_description = 'Миниатюра'


class AdminTimestampMixin:
    """Форматирует даты создания и обновления в админ-панели."""

    def created_at_display(self, obj):
        if not getattr(obj, 'created_at', None):
            return '-'
        local_time = timezone.localtime(obj.created_at)
        return format_html(
            '<span title="{}">{}</span><br><small style="color: #999;">{}</small>',
            obj.created_at.isoformat(),
            local_time.strftime('%d.%m.%Y'),
            local_time.strftime('%H:%M'),
        )

    created_at_display.short_description = 'Создано'
    created_at_display.admin_order_field = 'created_at'

    def updated_at_display(self, obj):
        if not getattr(obj, 'updated_at', None):
            return '-'
        local_time = timezone.localtime(obj.updated_at)
        return format_html(
            '<span title="{}">{}</span><br><small style="color: #999;">{}</small>',
            obj.updated_at.isoformat(),
            local_time.strftime('%d.%m.%Y'),
            local_time.strftime('%H:%M'),
        )

    updated_at_display.short_description = 'Обновлено'
    updated_at_display.admin_order_field = 'updated_at'


class AdminBooleanMixin:
    """Отображает булевы значения в админ-панели иконками."""

    def boolean_icon_display(self, value):
        if value:
            return format_html('<span style="color: #28a745; font-weight: bold;">✓</span>')
        return format_html('<span style="color: #dc3545;">✗</span>')
