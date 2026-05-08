from .base import *

if DEBUG:
    raise Exception("DEBUG must be False in production")

DEBUG = False

ALLOWED_HOSTS = [
    "your-backend.onrender.com",
]

CORS_ALLOWED_ORIGINS = [
    "https://sootheu-frontend-production.onrender.com",
]