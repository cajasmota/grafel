import os

ROOT_URLCONF = "urls"
BASE_PATH = os.environ.get("BASE_PATH", "/v1")
MOUNT_PATH = os.environ.get("MOUNT_PATH")
