"""
Общие представления проекта doc_manager.
"""

from django.shortcuts import render

__all__ = (
    'get_messages',
    'page_not_found_view',
)


def get_messages(request):
    """Возвращает только блок системных сообщений для HTMX."""
    return render(request, 'layout/components/messages.html')


def page_not_found_view(request, exception):
    """Обработчик ошибки 404."""
    return render(request, 'layout/404.html', status=404)
