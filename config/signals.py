from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from config.models.users import Profile  # Cambiar esta importación


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    else:
        # Solo guardar si el profile existe
        if hasattr(instance, "profile"):
            instance.profile.save()
