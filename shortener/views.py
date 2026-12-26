from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ShortLink
from .serializers import ShortLinkDetailSerializer, ShortLinkSerializer
from .utils import generate_code


class ShortLinkCreateView(APIView):
    """Create a short link for a valid URL; no authentication is required.

    The endpoint stays public (FR-001/FR-007), but the default token
    authentication (TokenAuthentication) is left enabled, so a request with
    a valid "Authorization: Token <key>" header authenticates and the new
    link is owned by that user. Anonymous requests create ownerless links.
    """

    # No authentication_classes override: the default TokenAuthentication
    # classes run, so a valid token authenticates the request; a missing
    # token leaves request.user anonymous. An invalid token is rejected
    # by DRF before the view (401 "Invalid token.").
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ShortLinkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        original_url = serializer.validated_data["url"]
        code = generate_code()
        user = request.user if request.user.is_authenticated else None
        ShortLink.objects.create(code=code, original_url=original_url, owner=user)

        short_url = request.build_absolute_uri(f"/{code}/")
        result = ShortLinkSerializer(
            {
                "code": code,
                "short_url": short_url,
                "original_url": original_url,
            }
        )
        return Response(result.data, status=status.HTTP_201_CREATED)


class ListMyLinksView(APIView):
    """List the short links created by the authenticated user (GET /api/links/mine/)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        links = ShortLink.objects.filter(owner=request.user).order_by("-created_at")
        data = [
            {
                "code": link.code,
                "short_url": request.build_absolute_uri(f"/{link.code}/"),
                "original_url": link.original_url,
                "created_at": link.created_at,
            }
            for link in links
        ]
        serializer = ShortLinkDetailSerializer(data, many=True)
        return Response(serializer.data)


def redirect_by_code(request, code):
    """Send a visitor to the stored original URL for an existing code.

    302 (not 301) keeps the mapping changeable and avoids permanent browser caching.
    Looking up the exact code means unknown or malformed codes simply produce a 404,
    with no redirect to an unintended destination (FR-007/FR-009).
    """
    link = get_object_or_404(ShortLink, code=code)
    return HttpResponseRedirect(link.original_url)
