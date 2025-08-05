from django.db import models

# Create your models here.
class GroupSettings(models.Model):
    group_id = models.CharField(max_length=64, unique=True)
    join_password = models.CharField(max_length=128)

class BlacklistUser(models.Model):
    line_user_id = models.CharField(max_length=64, unique=True)
    reason = models.TextField(blank=True)

class BlacklistWord(models.Model):
    word = models.CharField(max_length=50, unique=True)