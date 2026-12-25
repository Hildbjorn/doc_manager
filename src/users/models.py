import os
import re
import shutil
import uuid

from django.conf import settings
from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from common.utils.files import FileUtils

from .managers import ProfileManager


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
        if not self.nic_name and self.email:
            base_nic_name = re.sub(r'[^a-zA-Z0-9]', '', self.email.split('@')[0])
            base_nic_name = base_nic_name.upper() or 'USER'
            candidate = base_nic_name
            counter = 1
            while Profile.objects.filter(nic_name=candidate).exclude(
                pk=self.pk
            ).exists():
                candidate = f'{base_nic_name}_{counter:03}'
                counter += 1
            self.nic_name = candidate

        super().save(*args, **kwargs)

        if self.image:
            FileUtils.resize_and_crop_image(self.image.path, self.max_size)
            super().save(*args, **kwargs)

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
