"""
Утилиты для отправки электронной почты.
"""

import logging

from django.apps import apps
from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


class Communications:
    """Класс для управления коммуникациями."""

    @staticmethod
    def email_settings_ready() -> bool:
        """Проверяет, что настройки email позволяют отправить письмо."""
        backend = getattr(settings, 'EMAIL_BACKEND', '')
        if any(
            name in backend
            for name in ('console', 'locmem', 'dummy', 'filebased')
        ):
            return True

        required_settings = [
            'EMAIL_HOST',
            'EMAIL_PORT',
            'EMAIL_HOST_USER',
            'EMAIL_HOST_PASSWORD',
            'DEFAULT_FROM_EMAIL',
        ]
        for setting in required_settings:
            if not getattr(settings, setting, None):
                logger.warning('Настройка email не задана: %s', setting)
                return False
        return True

    @staticmethod
    def send_email(
        subject: str,
        message: str,
        recipient_list: list[str],
        html_message: str | None = None,
        fail_silently: bool = False,
    ) -> bool:
        """Отправляет email."""
        if not Communications.email_settings_ready():
            logger.warning(
                'Настройки email не заданы. Письмо не отправлено.',
                extra={
                    'subject': subject,
                    'recipients': recipient_list,
                    'message_preview': message[:100],
                },
            )
            print(f'\n{"=" * 50}')
            print('EMAIL (не отправлен — настройки не заданы):')
            print(f'Subject: {subject}')
            print(f'To: {", ".join(recipient_list)}')
            print(f'Message: {message[:200]}...')
            print(f'{"=" * 50}\n')
            return False

        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=recipient_list,
                html_message=html_message,
                fail_silently=fail_silently,
            )
            logger.info(
                'Email отправлен успешно: %s',
                subject,
                extra={'recipient_count': len(recipient_list)},
            )
            return True
        except Exception as exc:
            logger.error(
                'Ошибка при отправке email: %s',
                exc,
                extra={'subject': subject, 'recipients': recipient_list},
                exc_info=True,
            )
            if not fail_silently:
                raise
            return False

    @staticmethod
    def send_email_to_user(
        subject: str,
        message: str,
        email: str,
        html_message: str | None = None,
    ) -> bool:
        """Отправляет email пользователю."""
        if not email:
            logger.warning('Не указан email получателя')
            return False

        return Communications.send_email(
            subject=subject,
            message=message,
            recipient_list=[email],
            html_message=html_message,
            fail_silently=True,
        )

    @staticmethod
    def send_email_to_team(
        subject: str,
        message: str,
        html_message: str | None = None,
        include_superusers: bool = True,
        include_staff: bool = True,
    ) -> bool:
        """Отправляет email команде (суперпользователям и staff)."""
        try:
            try:
                user_model = apps.get_model('users', 'Profile')
            except LookupError:
                from django.contrib.auth.models import User as user_model  # noqa: N813

            recipients = []
            if include_superusers:
                recipients.extend(
                    user.email
                    for user in user_model.objects.filter(is_superuser=True)
                    if user.email
                )
            if include_staff:
                recipients.extend(
                    user.email
                    for user in user_model.objects.filter(is_staff=True)
                    if user.email
                )

            recipients = list(set(recipients))
            if not recipients:
                logger.warning('Нет получателей для отправки письма команде')
                return False

            return Communications.send_email(
                subject=subject,
                message=message,
                recipient_list=recipients,
                html_message=html_message,
                fail_silently=True,
            )
        except Exception as exc:
            logger.error(
                'Ошибка при отправке письма команде: %s',
                exc,
                exc_info=True,
            )
            return False
