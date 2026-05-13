from .base import *

if DEBUG:
    raise Exception("DEBUG must be False in production")

DEBUG = False

if SECRET_KEY == "unsafe-development-secret-key":
    raise Exception("Production SECRET_KEY missing")

ALLOWED_HOSTS = [
    "your-backend.onrender.com",
]

CORS_ALLOWED_ORIGINS = [
    "https://sootheu-frontend-production.onrender.com",
]