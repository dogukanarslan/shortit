import secrets
import string

from .models import ShortLink

# URL-safe base62 keeps codes short and free of characters needing escaping in a path.
CODE_ALPHABET = string.ascii_letters + string.digits
CODE_LENGTH = 7
MAX_ATTEMPTS = 5


def generate_code():
    """Return a short code that is not already stored.

    secrets (not random) avoids predictable/sequential codes. A collision is
    astronomically unlikely at 62^7 possibilities, but we retry a few times and
    let the DB's unique constraint remain the final guard against concurrent races.
    """
    for _ in range(MAX_ATTEMPTS):
        code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))
        if not ShortLink.objects.filter(code=code).exists():
            return code
    raise RuntimeError("Could not generate a unique short code after repeated attempts")
