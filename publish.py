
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
FORCED = os.getenv("FORCE_CATEGORY", "")

API = "https://graph.facebook.com/v27.0"

HEADERS = {
    "Authorization": f"Bearer {TOKEN}"
}

now = datetime.now(ZoneInfo("Europe/Istanbul"))
today = now.strftime("%Y-%m-%d")

# Kategori secimi

if FORCED in ("sports", "lifestyle"):
    category = FORCED
elif SCHEDULE.startswith("0 5 "):
    category = "sports"
elif SCHEDULE.startswith("0 15 "):
    category = "lifestyle"
else:
    category = "sports" if now.hour < 12 else "lifestyle"

print("Paylasim kategorisi:", category)

# Fotograf bulma

if EVENT == "workflow_dispatch":
    photos = sorted(
        Path("content").glob(
            f"{today}_{category}_test_*.jpg"
        ),
        key=lambda p: p.name,
        reverse=True
    )
else:
    photos = list(
        Path("content").glob(
            f"{today}_{category}.jpg"
        )
    )

if not photos:
    raise SystemExit(
        "Paylasilacak fotograf bulunamadi."
    )

photo = photos[0]
marker = photo.with_suffix(".published")

if marker.exists():
    print("Bu fotograf zaten paylasilmis.")
    raise SystemExit(0)

# GitHub fotograf adresi

sha = subprocess.check_output(
    ["git", "rev-parse", "HEAD"],
    text=True
).strip()

image_url = (
    f"https://raw.githubusercontent.com/"
    f"{REPO}/{sha}/{photo.as_posix()}"
)

# Instagram aciklamasi

caption_file = photo.with_suffix(".txt")

if caption_file.exists():
    caption = caption_file.read_text(
        encoding="utf-8"
    )
else:
    caption = (
        "Bugünden güzel bir kare. ✨"
        "\n\n#istanbul #lifestyle"
    )

# Instagram API fonksiyonu

def api_request(method, endpoint, **kwargs):

    response = requests.request(
        method,
        f"{API}/{endpoint}",
        headers=HEADERS,
        timeout=60,
        **kwargs
    )

    try:
        data = response.json()
    except ValueError:
        raise RuntimeError(
            f"Instagram HTTP hatasi: "
            f"{response.status_code}"
        )

    if not response.ok or "error" in data:
        raise RuntimeError(
            str(data).replace(TOKEN, "***")
        )

    return data

# Fotograf adresini kontrol et

print("Fotograf URL kontrol ediliyor...")

for attempt in range(6):

    response = requests.get(
        image_url,
        timeout=30
    )

    if response.ok:
        break

    time.sleep(10)

else:
    raise RuntimeError(
        "Fotograf URL adresi erisilemiyor."
    )

# Instagram medya olusturma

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

# Medya hazir olana kadar bekle

for attempt in range(30):

    status = api_request(
        "GET",
        creation_id,
        params={
            "fields": "status_code"
        }
    ).get("status_code")

    print("Medya durumu:", status)

    if status == "FINISHED":
        break

    if status in ("ERROR", "EXPIRED"):
        raise RuntimeError(
            "Instagram medya hatasi."
        )

    time.sleep(10)

else:
    raise RuntimeError(
        "Medya hazirlama zaman asimi."
    )

# Instagram paylasimi

published = api_request(
    "POST",
    f"{USER_ID}/media_publish",
    data={
        "creation_id": creation_id
    }
)

# Tekrar paylasimi engelle

marker.write_text(
    published["id"],
    encoding="utf-8"
)

print("SELINBOT V5.2 PAYLASIM BASARILI!")
print("Kategori:", category)
print("Gonderi ID:", published["id"])
