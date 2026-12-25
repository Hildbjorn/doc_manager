"""Представления API: проверка доступности и профиль текущего пользователя."""

from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import ProfileSerializer


class HealthView(APIView):
    """Эндпоинт проверки работоспособности API, доступен без входа."""

    authentication_classes = ()
    permission_classes = ()

    def get(self, request):
        return Response(
            {
                'status': 'ok',
                'version': 'v1',
                'time': timezone.now().isoformat(),
            }
        )


class MeView(APIView):
    """Данные профиля текущего пользователя."""

    permission_classes = (IsAuthenticated,)

    def get(self, request):
        serializer = ProfileSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)
