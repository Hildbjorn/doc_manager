"""Сериализаторы API."""

from rest_framework import serializers

from users.models import Profile


class ProfileSerializer(serializers.ModelSerializer):
    """Публичные данные профиля текущего пользователя."""

    class Meta:
        model = Profile
        fields = (
            'id',
            'email',
            'nic_name',
            'first_name',
            'middle_name',
            'last_name',
            'phone',
            'company',
            'position',
            'reg_number',
            'date_joined',
        )
        read_only_fields = fields
