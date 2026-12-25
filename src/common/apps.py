from django.apps import AppConfig


class CommonConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'common'
    verbose_name = 'Общие утилиты'

    def ready(self):
        from django.conf import settings
        from django.contrib import admin
        from django.db.backends.signals import connection_created
        from django.dispatch import receiver

        admin.site.site_header = settings.SITE_NAME
        admin.site.site_title = settings.SITE_NAME
        admin.site.index_title = 'Панель управления'

        @receiver(connection_created)
        def configure_sqlite(sender, connection, **kwargs):
            """Включает WAL и умеренный fsync для SQLite."""
            if connection.vendor == 'sqlite':
                with connection.cursor() as cursor:
                    cursor.execute('PRAGMA journal_mode=WAL;')
                    cursor.execute('PRAGMA synchronous=NORMAL;')
