"""Register and login endpoints (spec 002-user-auth).

Register: POST /api/auth/register/ with {"username", "password", "email"}.
Login: POST /api/auth/login/ with {"username", "password"}; returns a DRF
token (rest_framework.authtoken) that callers pass as "Authorization: Token <key>".
"""

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token


class RegisterView(APIView):
    """Create an account. Anonymous-only: no token auth is attempted."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")
        email = request.data.get("email")

        missing = [
            name
            for name in ("username", "password", "email")
            if not request.data.get(name)
        ]
        if missing:
            return Response(
                {"errors": [f"{name} is required." for name in missing]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if User.objects.filter(username=username).exists():
            return Response(
                {"errors": ["A user with that username already exists."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            EmailValidator()(email)
        except ValidationError:
            return Response(
                {"errors": ["Enter a valid email address."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = User.objects.create_user(username=username, password=password, email=email)
        # Never expose the password (or any unusable field) in the response.
        return Response(
            {"id": user.id, "username": user.username, "email": user.email},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """Authenticate with username/password and return a token."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")
        if not username or not password:
            return Response(
                {"errors": ["username and password are required."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = authenticate(request, username=username, password=password)
        if user is None:
            return Response(
                {"errors": ["Invalid username or password."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key})
