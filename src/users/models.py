import logging
import os
import re
import shutil
import uuid

from django.conf import settings
from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from common.utils.files import FileUtils

from .managers import ProfileManager

logger = logging.getLogger(__name__)


class Profile(AbstractBaseUser, PermissionsMixin):
    """Универсальный профиль пользователя с авторизацией по e-mail."""

    email = models.EmailField(_('E-mail'), unique=True)

    reg_number = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True,
        verbose_name='Регистрационный номер',
    )

    nic_name = models.CharField(
        max_length=100,
        verbose_name='Псевдоним',
        null=True,
        blank=True,
    )

    dir_name = 'avatar'
    image = models.ImageField(
        upload_to=FileUtils.set_correct_file_path,
        null=True,
        blank=True,
        verbose_name='Аватар',
    )
    max_size = (300, 300)

    first_name = models.CharField(
        max_length=100,
        verbose_name='Имя',
        null=True,
        blank=True,
    )
    middle_name = models.CharField(
        max_length=100,
        verbose_name='Отчество',
        null=True,
        blank=True,
    )
    last_name = models.CharField(
        max_length=100,
        verbose_name='Фамилия',
        null=True,
        blank=True,
    )
    phone = models.CharField(
        max_length=20,
        unique=False,
        null=True,
        blank=True,
        verbose_name='Телефон',
        db_index=True,
    )

    agreement = models.BooleanField(
        default=True,
        verbose_name='Согласие на обработку персональных данных',
    )
    subscribe = models.BooleanField(
        default=False,
        verbose_name='Подписка на рассылку',
    )

    is_staff = models.BooleanField(default=False, verbose_name='В команде')
    is_active = models.BooleanField(default=False, verbose_name='Активный')
    date_joined = models.DateTimeField(default=timezone.now)

    company = models.CharField(
        max_length=255,
        verbose_name='Компания',
        null=True,
        blank=True,
    )
    position = models.CharField(
        max_length=255,
        verbose_name='Должность',
        null=True,
        blank=True,
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = ProfileManager()

    def save(self, *args, **kwargs):
        if self.email:
            self.email = self.email.strip().lower()
        if self.nic_name:
            self.nic_name = self.nic_name.strip().upper()
        if not self.nic_name and self.email:
            self.nic_name = self._generate_nic_name()

        update_fields = kwargs.get('update_fields')
        process_image = bool(self.image) and (
            update_fields is None or 'image' in update_fields
        )
        if process_image and self.pk:
            old_image = (
                Profile.objects.filter(pk=self.pk)
                .values_list('image', flat=True)
                .first()
            )
            process_image = old_image != self.image.name

        super().save(*args, **kwargs)

        if process_image and self.image:
            try:
                FileUtils.resize_and_crop_image(self.image.path, self.max_size)
            except (FileNotFoundError, OSError, RuntimeError) as exc:
                logger.warning(
                    'Не удалось обработать аватар профиля %s: %s',
                    self.pk,
                    exc,
                )

    def _generate_nic_name(self) -> str:
        """Строит свободный псевдоним из локальной части e-mail."""
        local_part = self.email.split('@')[0] if self.email else ''
        base = re.sub(r'[^A-Z0-9]', '', local_part.upper()) or 'USER'
        candidate = base
        counter = 1
        while (
            Profile.objects.filter(nic_name__iexact=candidate)
            .exclude(pk=self.pk)
            .exists()
        ):
            candidate = f'{base}_{counter:03d}'
            counter += 1
        return candidate

    def clean(self):
        super().clean()
        if self.email:
            self.email = self.email.strip().lower()
        if self.nic_name:
            self.nic_name = self.nic_name.strip().upper()

    def delete(self, *args, **kwargs):
        """Удаляет объект, связанные файлы и пустые директории."""
        image_path = self.image.path if self.image else None
        class_name = self.__class__.__name__.lower()
        named_folder = (
            getattr(self, 'slug', None)
            or getattr(self, 'nic_name', None)
            or str(getattr(self, 'id', 'no_id'))
        )
        named_folder = (
            re.sub(r'[\W]', '_', named_folder.strip())
            if named_folder
            else 'no_id'
        )
        user_folder_path = os.path.join(
            settings.MEDIA_ROOT,
            class_name,
            named_folder,
        )

        super().delete(*args, **kwargs)

        if image_path and os.path.isfile(image_path):
            try:
                os.remove(image_path)
            except OSError:
                pass

        if os.path.isdir(user_folder_path):
            try:
                shutil.rmtree(user_folder_path)
            except OSError:
                pass

        FileUtils.remove_empty_dirs(settings.MEDIA_ROOT)

    def __str__(self):
        if self.nic_name:
            if not self.first_name or not self.last_name:
                return str(self.nic_name)
            if not self.middle_name:
                return f'{self.last_name} {self.first_name}'
            return f'{self.last_name} {self.first_name} {self.middle_name}'
        return str(self.email)

    class Meta:
        verbose_name = 'Профиль пользователя'
        verbose_name_plural = 'Профили пользователей'
        ordering = [
            '-is_staff',
            '-is_active',
            'last_name',
            'first_name',
            'middle_name',
        ]
        constraints = [
            models.UniqueConstraint(
                Lower('email'),
                name='uniq_profile_email_lower',
            ),
            models.UniqueConstraint(
                Lower('nic_name'),
                name='uniq_profile_nic_name',
            ),
        ]
