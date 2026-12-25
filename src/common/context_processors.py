from django.conf import settings


def site_context(request):
    """Добавляет название и описание сайта в контекст шаблонов."""
    return {
        'site_name': getattr(settings, 'SITE_NAME', 'ДелоПоток'),
        'site_description': getattr(
            settings,
            'SITE_DESCRIPTION',
            'Журнал документов и контроль поручений',
        ),
    }
