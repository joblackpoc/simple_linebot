# account/signals.py
from django.contrib.auth.models import User
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.core.cache import cache
from django.utils import timezone
from .models import UserProfile

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.get_or_create(
            user=instance,
            defaults={
                'last_otp_used': '',
                'otp_generated_at': None,
                'failed_login_attempts': 0,
                'last_failed_login': None
            }
        )

@receiver(pre_save, sender=User)
def clear_auth_cache_on_password_change(sender, instance, **kwargs):
    if instance.pk:
        try:
            old_user = User.objects.get(pk=instance.pk)
            if old_user.password != instance.password:
                cache_keys = [
                    f"2fa_attempts_{instance.id}",
                    f"login_attempts_{instance.id}",
                ]
                for key in cache_keys:
                    cache.delete(key)
        except User.DoesNotExist:
            pass