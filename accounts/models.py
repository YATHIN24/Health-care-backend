# accounts/models.py
from django.db import models
from django.contrib.auth.models import User
import uuid
import os

def avatar_upload_path(instance, filename):
    base, ext = os.path.splitext(filename)
    # unique names to avoid browser caching the same path
    return f'avatars/user_{instance.user_id}/{uuid.uuid4().hex}{ext}'

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to=avatar_upload_path, blank=True, null=True)

    def __str__(self):
        return f'Profile({self.user.username})'
