from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ShortLink
from .serializers import ShortLinkSerializer
from .utils import generate_code


class ShortLinkCreateView(APIView):
    """Create a short link for a valid URL; no authentication is required."""

    # Explicitly no auth classes: the endpoint is fully public (FR-001).
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ShortLinkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        original_url = serializer.validated_data["url"]
        code = generate_code()
        ShortLink.objects.create(code=code, original_url=original_url)

        short_url = request.build_absolute_uri(f"/{code}/")
        result = ShortLinkSerializer(
            {
                "code": code,
                "short_url": short_url,
                "original_url": original_url,
            }
        )
        return Response(result.data, status=status.HTTP_201_CREATED)


def redirect_by_code(request, code):
    """Send a visitor to the stored original URL for an existing code.

    302 (not 301) keeps the mapping changeable and avoids permanent browser caching.
    Looking up the exact code means unknown or malformed codes simply produce a 404,
    with no redirect to an unintended destination (FR-007/FR-009).
    """
    link = get_object_or_404(ShortLink, code=code)
    return HttpResponseRedirect(link.original_url)
