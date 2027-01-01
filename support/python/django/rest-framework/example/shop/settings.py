ROOT_URLCONF = "shop.urls"
DEBUG = True
MEDIA_URL = "/media/"
MEDIA_ROOT = "/tmp/media"
DEFAULT_PERMISSION_CLASSES = ["rest_framework.permissions.IsAuthenticated"]
