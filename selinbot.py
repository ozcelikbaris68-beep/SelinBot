
import os
import time
import random
import base64
import requests
import subprocess
import tempfile

from pathlib import Path
from io import BytesIO
from PIL import Image
from urllib.parse import quote
from datetime import datetime
from zoneinfo import ZoneInfo

# API AYARLARI

KEY = os.environ["POLLINATIONS_API_KEY"]
TOKEN = os.environ["IG_ACCESS_TOKEN"]
USER_ID = os.environ["IG_USER_ID"]
REPO = os.environ["GITHUB_REPOSITORY"]

POLLINATIONS = "https://gen.pollinations.ai"
INSTAGRAM = "https://graph.facebook.com/v27.0"

IMAGE_MODEL = "black-forest-labs/flux.2-klein-4b"
VIDEO_MODEL = "alibaba/wan-2.2-fast"

AI_HEADERS = {
    "Authorization": f"Bearer {KEY}"
}

IG_HEADERS = {
    "Authorization": f"Bearer {TOKEN}"
}

REFERENCE = Path("selin.jpg")

now = datetime.now(
    ZoneInfo("Europe/Istanbul")
)

event = os.getenv("GITHUB_EVENT_NAME", "")
schedule = os.getenv("BOT_SCHEDULE", "")

# ICERIK SECIMI

if event == "workflow_dispatch":

    content_type = os.getenv(
        "CONTENT_TYPE", "photo"
    )

    category = os.getenv(
        "CATEGORY", "sports"
    )

elif schedule == "0 17 * * 0":

    content_type = "reels"
    category = "sports"

elif schedule == "0 5 * * *":

    content_type = "photo"
    category = "sports"

else:

    content_type = "photo"
    category = "lifestyle"

if content_type not in ("photo", "reels"):
    raise SystemExit("Gecersiz icerik turu.")

if category not in ("sports", "lifestyle"):
    raise SystemExit("Gecersiz kategori.")

print("SELINBOT V6.4")
print("Icerik:", content_type)
print("Kategori:", category)

# DOSYA AYARLARI

folder = Path(
    "content" if content_type == "photo"
    else "reels"
)

folder.mkdir(exist_ok=True)

if event == "workflow_dispatch":

    stamp = now.strftime(
        "%Y-%m-%d_%H%M%S_%f"
