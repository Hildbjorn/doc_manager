"""
Маршруты проекта doc_manager.
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from .views import get_messages

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('home.urls')),
    path('account/', include('users.urls')),
    path('api/', include('api.urls')),
    path('captcha/', include('captcha.urls')),
    path('get-messages/', get_messages, name='get_messages'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = 'doc_manager.views.page_not_found_view'
