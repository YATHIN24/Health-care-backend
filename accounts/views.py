# accounts/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from django.db import IntegrityError

from .serializers import CurrentUserSerializer
from .models import Profile

class SignupAPIView(APIView):
    def post(self, request):
        first_name = request.data.get('first_name', '').strip()
        last_name  = request.data.get('last_name', '').strip()
        username   = request.data.get('username', '').strip()
        email      = request.data.get('email', '').strip()
        password   = request.data.get('password', '')

        if not all([first_name, last_name, username, email, password]):
            return Response({'error': 'All fields are required.'}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(username=username).exists():
            return Response({'error': 'Username already exists.'}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(email=email).exists():
            return Response({'error': 'Email already registered.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
            )
        except IntegrityError:
            return Response({'error': 'Could not create user.'}, status=status.HTTP_400_BAD_REQUEST)

        return Response({'message': 'Account created successfully'}, status=status.HTTP_201_CREATED)

class LoginAPIView(APIView):
    def post(self, request):
        login_id = request.data.get('email') or request.data.get('username')
        password = request.data.get('password')

        if login_id and '@' in login_id:
            try:
                user_obj = User.objects.get(email=login_id)
                login_username = user_obj.username
            except User.DoesNotExist:
                login_username = login_id
        else:
            login_username = login_id

        user = authenticate(username=login_username, password=password)
        if user:
            token, _ = Token.objects.get_or_create(user=user)
            return Response({'token': token.key, 'message': 'Login successful'})
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_400_BAD_REQUEST)

class AdminLoginAPIView(APIView):
    def post(self, request):
        login_id = request.data.get('email') or request.data.get('username')
        password = request.data.get('password')

        if login_id and '@' in login_id:
            try:
                user_obj = User.objects.get(email=login_id)
                login_username = user_obj.username
            except User.DoesNotExist:
                login_username = login_id
        else:
            login_username = login_id

        user = authenticate(username=login_username, password=password)
        if user and user.is_staff:
            token, _ = Token.objects.get_or_create(user=user)
            return Response({'token': token.key, 'message': 'Admin login successful'})
        return Response({'error': 'Invalid credentials or not an admin.'}, status=status.HTTP_400_BAD_REQUEST)

class MeAPIView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]  # allow multipart/form-data

    def get(self, request):
        serializer = CurrentUserSerializer(request.user, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request):
        user = request.user

        # Partial updates for user fields
        for f in ('first_name', 'last_name', 'username', 'email'):
            v = request.data.get(f, None)
            if v is not None:
                setattr(user, f, v)
        user.save()

        # Avatar upload (optional)
        avatar_file = request.FILES.get('avatar')
        if avatar_file:
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.avatar = avatar_file
            profile.save()

        # Return serialized with context so avatar can be absolute if needed
        return Response(CurrentUserSerializer(user, context={'request': request}).data, status=status.HTTP_200_OK)
