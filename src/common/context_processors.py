from django.conf import settings


def site_context(request):
    """Добавляет название и описание сайта в контекст шаблонов."""
    return {
        'site_name': getattr(settings, 'SITE_NAME', 'Django Project'),
        'site_description': getattr(
            settings,
            'SITE_DESCRIPTION',
            'Заготовка проекта Django',
        ),
    }
