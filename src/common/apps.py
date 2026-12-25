from django.apps import AppConfig


class CommonConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'common'
    verbose_name = 'Общие утилиты'

    def ready(self):
        from django.conf import settings
        from django.contrib import admin

        admin.site.site_header = settings.SITE_NAME
        admin.site.site_title = settings.SITE_NAME
        admin.site.index_title = 'Панель управления'
