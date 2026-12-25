"""Аутентификация по e-mail без учёта регистра."""

from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend


class EmailBackend(ModelBackend):
    """Ищет пользователя по e-mail, игнорируя регистр символов."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        user_model = get_user_model()
        if username is None:
            username = kwargs.get(user_model.USERNAME_FIELD)
        if not username or password is None:
            return None

        lookup = {f'{user_model.USERNAME_FIELD}__iexact': username.strip()}
        try:
            user = user_model._default_manager.get(**lookup)
        except user_model.DoesNotExist:
            # Выполняем хеширование, чтобы время ответа не зависело от того,
            # существует ли пользователь.
            user_model().set_password(password)
            return None

        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
