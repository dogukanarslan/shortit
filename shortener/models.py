from django.conf import settings
from django.db import models


class ShortLink(models.Model):
    code = models.CharField(max_length=16, unique=True)
    original_url = models.URLField(max_length=2048)
    created_at = models.DateTimeField(auto_now_add=True)

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="short_links",
    )

    def __str__(self):
        return self.code
