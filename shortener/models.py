from django.conf import settings
from django.db import models


class ShortLink(models.Model):
    # unique=True creates a DB-level unique index (so a separate db_index would be
    # redundant) and guards against collisions when two requests generate a code
    # at the same time.
    code = models.CharField(max_length=16, unique=True)

    # Store the submitted URL exactly as given (no normalization) so a redirect
    # sends visitors to the original destination unchanged (FR-008).
    original_url = models.URLField(max_length=2048)
    created_at = models.DateTimeField(auto_now_add=True)

    # Optional owner: null for anonymous-created links (see specs/002-user-auth).
    # CASCADE mirrors the spec; related_name gives user.short_links access.
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="short_links",
    )

    def __str__(self):
        return self.code
