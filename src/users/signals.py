from django.db.models.signals import post_delete, pre_save
from django.dispatch import receiver

from .models import Profile


@receiver(pre_save, sender=Profile)
def delete_old_avatar_on_change(sender, instance, **kwargs):
    """Удаляет старый файл аватара при его замене."""
    if not instance.pk:
        return

    try:
        old_profile = sender.objects.get(pk=instance.pk)
    except sender.DoesNotExist:
        return

    old_image = old_profile.image
    new_image = instance.image
    old_name = old_image.name if old_image else ''
    new_name = new_image.name if new_image else ''

    if old_name and old_name != new_name:
        old_image.delete(save=False)


@receiver(post_delete, sender=Profile)
def delete_avatar_on_delete(sender, instance, **kwargs):
    """Удаляет файл аватара при удалении профиля."""
    image = instance.image
    if image and image.name and image.storage.exists(image.name):
        image.delete(save=False)
