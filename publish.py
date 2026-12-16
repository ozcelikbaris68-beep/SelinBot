
import os
import time
import requests
import subprocess
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

TOKEN = os.environ["IG_ACCESS_TOKEN"]
USER_ID = os.environ["IG_USER_ID"]
REPO = os.environ["GITHUB_REPOSITORY"]
EVENT = os.getenv("GITHUB_EVENT_NAME", "")
SCHEDULE = os.getenv("BOT_SCHEDULE", "")

API = "https://graph.facebook.com/v27.0"
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

now = datetime.now(ZoneInfo("Europe/Istanbul"))
today = now.strftime("%Y-%m-%d")

category = (
    "sports" if SCHEDULE.startswith("0 5 ")
    else "lifestyle" if SCHEDULE.startswith("0 15 ")
    else None
)

if EVENT == "workflow_dispatch":
    photos = sorted(
        Path("content").glob(f"{today}_*_test_*.jpg"),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )
else:
    photos = list(
        Path("content").glob(f"{today}_{category}.jpg")
    )

if not photos:
    raise SystemExit("Paylasilacak fotograf bulunamadi.")

photo = photos[0]
marker = photo.with_suffix(".published")

if marker.exists():
    print("Bu fotograf zaten paylasilmis.")
    raise SystemExit(0)

sha = subprocess.check_output(
    ["git", "rev-parse", "HEAD"],
    text=True
).strip()

image_url = (
    f"https://raw.githubusercontent.com/"
    f"{REPO}/{sha}/{photo.as_posix()}"
)

caption_file = photo.with_suffix(".txt")

caption = (
    caption_file.read_text(encoding="utf-8")
    if caption_file.exists()
    else "Bugunden bir kare. #istanbul #lifestyle"
)

if "AI-generated" not in caption:
    caption += "\n\nSanal influencer | AI-generated"

def api_request(method, endpoint, **kwargs):
    response = requests.request(
        method,
        f"{API}/{endpoint}",
        headers=HEADERS,
        timeout=60,
        **kwargs
    )

    data = response.json()

    if not response.ok or "error" in data:
        raise RuntimeError(
            str(data).replace(TOKEN, "***")
        )

    return data

for attempt in range(6):
    response = requests.get(image_url, timeout=30)

    if response.ok:
        break

    time.sleep(10)
else:
    raise RuntimeError("Fotograf URL adresi erisilemiyor.")

print("Instagram fotografi hazirlaniyor...")

container = api_request(
    "POST",
    f"{USER_ID}/media",
    data={
        "image_url": image_url,
        "caption": caption
    }
)

creation_id = container["id"]

for attempt in range(30):
    status = api_request(
        "GET",
        creation_id,
        params={"fields": "status_code"}
    ).get("status_code")

    print("Medya durumu:", status)

    if status == "FINISHED":
        break

    if status in ("ERROR", "EXPIRED"):
        raise RuntimeError("Instagram medya hatasi.")

    time.sleep(10)
else:
    raise RuntimeError("Medya hazirlama zaman asimi.")

published = api_request(
    "POST",
    f"{USER_ID}/media_publish",
    data={"creation_id": creation_id}
)

marker.write_text(
    published["id"],
    encoding="utf-8"
)

print("SELINBOT PAYLASIM BASARILI!")
print("Gonderi ID:", published["id"])
