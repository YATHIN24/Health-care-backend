# accounts/serializers.py
from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Profile

User = get_user_model()

class ProfileSerializer(serializers.ModelSerializer):
    # use_url=True emits a URL; DRF will build relative or absolute depending on context
    avatar = serializers.ImageField(read_only=True, use_url=True)

    class Meta:
        model = Profile
        fields = ('avatar',)

class CurrentUserSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    profile = ProfileSerializer(read_only=True)
    # Also expose a top-level avatar for convenience in the frontend:
    avatar = serializers.ImageField(source='profile.avatar', read_only=True, use_url=True)

    class Meta:
        model = User
        fields = ("id", "username", "email", "first_name", "last_name", "name", "avatar", "profile")

    def get_name(self, obj):
        full = obj.get_full_name()
        return full if full else obj.first_name or obj.username
