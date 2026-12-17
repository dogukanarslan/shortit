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

    def __str__(self):
        return self.code
