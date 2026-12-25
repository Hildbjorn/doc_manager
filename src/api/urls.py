"""Маршруты API."""

from django.urls import path

from .views import HealthView, MeView

urlpatterns = [
    path('health/', HealthView.as_view(), name='api_health'),
    path('me/', MeView.as_view(), name='api_me'),
]
