# accounts/models.py
from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone
import pyotp
from datetime import timedelta


def user_profile_pic_path(instance, filename):
    return f'profile_pics/user_{instance.user.id}/{filename}'

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    totp_secret = models.CharField(max_length=32, blank=True)
    is_2fa_enabled = models.BooleanField(default=False)
    last_otp_used = models.CharField(max_length=6, blank=True, null=True)
    otp_generated_at = models.DateTimeField(null=True, blank=True)
    profile_picture = models.ImageField(
        upload_to=user_profile_pic_path,
        null=True,
        blank=True,
        default='profile_pics/default.png'
    )
    
    def verify_totp(self, token):
        """Verify TOTP token with drift protection and replay attack prevention"""
        if not self.totp_secret:
            return False
            
        # Prevent token reuse
        if self.last_otp_used == token and self.otp_generated_at:
            if timezone.now() - self.otp_generated_at < timedelta(seconds=30):
                return False
                
        totp = pyotp.TOTP(self.totp_secret)
        is_valid = totp.verify(token, valid_window=1)  # Allow 30s before/after
        
        if is_valid:
            self.last_otp_used = token
            self.otp_generated_at = timezone.now()
            self.save()
            
        return is_valid
        
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    def save(self, *args, **kwargs):
        # Delete old file when updating
        try:
            old = UserProfile.objects.get(pk=self.pk)
            if old.profile_picture != self.profile_picture:
                old.profile_picture.delete(save=False)
        except UserProfile.DoesNotExist:
            pass
        super().save(*args, **kwargs)