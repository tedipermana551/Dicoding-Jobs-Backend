"""
Settings used only when running the tests suite (pytest-django's
DJANGO_SETTINGS_MODULE, see pytest.ini).

Tests should never depend on a real MySQL server being up and configured -
that's a separate concern from "does the code behave correctly". This
swaps in a fast, throwaway in-memory SQLite database for that reason.
"""
from .settings import *  # noqa: F401,F403

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

# Fast password hashing in tests (irrelevant here since there's no auth, but
# harmless to keep if auth is added later).
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]