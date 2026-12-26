from urllib.parse import urlparse

from rest_framework import serializers

ALLOWED_SCHEMES = {"http", "https"}


class ShortLinkSerializer(serializers.Serializer):
    """Validates submitted URLs and describes the creation response.

    `url` is write-only so the returned body contains only code, short_url and
    original_url; the stored value is returned unchanged (no normalization).
    """

    url = serializers.URLField(max_length=2048, write_only=True)
    code = serializers.CharField(read_only=True)
    short_url = serializers.CharField(read_only=True)
    original_url = serializers.CharField(read_only=True)

    def validate_url(self, value):
        # URLField alone accepts other schemes (e.g. ftp); be explicit about
        # http/https only and return the original string unchanged.
        parsed = urlparse(value)
        if parsed.scheme not in ALLOWED_SCHEMES or not parsed.netloc:
            raise serializers.ValidationError("Enter a valid absolute http or https URL.")
        return value


class ShortLinkDetailSerializer(serializers.Serializer):
    """Read representation of a short link, as returned by the "my links" endpoint.

    Fields exactly per contracts/api.md: code, short_url, original_url, created_at.
    """

    code = serializers.CharField(read_only=True)
    short_url = serializers.CharField(read_only=True)
    original_url = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
