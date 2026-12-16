import os
import random
import base64
import requests
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image
from io import BytesIO

print("SelinBot V4.0 baslatildi.")

KEY = os.getenv("POLLINATIONS_API_KEY")
API = "https://gen.pollinations.ai"
MODEL = "black-forest-labs/flux.2-klein-4b"

if not KEY:
    raise RuntimeError("API anahtari bulunamadi.")

if not Path("selin.jpg").is_file():
    raise RuntimeError("selin.jpg bulunamadi.")

headers = {
    "Authorization": f"Bearer {KEY}"
}

now = datetime.now(ZoneInfo("Europe/Istanbul"))
date = now.strftime("%Y-%m-%d")

category = "sport" if now.hour < 15 else "lifestyle"

sport_scenes = [
    "performing bodyweight squats at a gym",
    "running on a treadmill",
    "doing dumbbell exercises",
    "stretching on a yoga mat",
    "taking a mirror selfie at the gym",
    "holding a water bottle after exercise"
]

life_scenes = [
    "drinking coffee at a modern cafe",
    "walking through Istanbul",
    "reading a book near a window",
    "shopping at a mall",
    "walking in a beautiful park",
    "having breakfast at a cafe"
]

sport_outfits = [
    "black leggings and white sports top",
    "grey fitness outfit",
    "navy blue sportswear",
    "pink sports top and black leggings"
]

life_outfits = [
    "white shirt and blue jeans",
    "black casual dress",
    "beige sweater and jeans",
    "stylish casual streetwear"
]

if category == "sport":
    scene = random.choice(sport_scenes)
    outfit = random.choice(sport_outfits)
else:
    scene = random.choice(life_scenes)
    outfit = random.choice(life_outfits)

prompt = f"""
Create a new photorealistic photograph of the
same fictional adult virtual influencer
shown in the reference image.

Preserve her facial identity, facial proportions,
brown eyes, dark brown hair and natural freckles.

She is {scene}.
She is wearing {outfit}.

Change the pose, outfit and background.
Keep the same recognizable facial identity.
Natural skin texture, realistic anatomy,
natural lighting, professional photography,
vertical Instagram composition.
"""

os.makedirs("content", exist_ok=True)

path = Path(f"content/{date}_{category}.jpg")

if path.exists():
    print("Bugunun fotografi zaten mevcut.")
    raise SystemExit(0)

print("Kategori:", category)
print("Model:", MODEL)
print("Referans fotograf yukleniyor...")

buffer = BytesIO()

with Image.open("selin.jpg") as reference:
    reference.convert("RGB").save(buffer, format="JPEG")

buffer.seek(0)

response = requests.post(
    f"{API}/v1/images/edits",
    headers=headers,
    files={
        "image": (
            "selin.jpg",
            buffer,
            "image/jpeg"
        )
    },
    data={
        "model": MODEL,
        "prompt": prompt,
        "size": "768x1024",
        "n": "1",
        "response_format": "b64_json",
        "seed": str(random.randint(1, 999999999))
    },
    timeout=240
)

if response.status_code != 200:
    print("API Error:", response.text[:1500])
    response.raise_for_status()

result = response.json()["data"][0]

if result.get("b64_json"):
    raw = base64.b64decode(result["b64_json"])
elif result.get("url"):
    download = requests.get(result["url"], timeout=60)
    download.raise_for_status()
    raw = download.content
else:
    raise RuntimeError("Fotograf verisi bulunamadi.")

image = Image.open(BytesIO(raw)).convert("RGB")
image.save(path, quality=95)

caption = (
    "Bugun kendime zaman ayirdim. "
    "#fitness #lifestyle #virtualinfluencer "
    "#aigenerated"
)

path.with_suffix(".txt").write_text(
    caption,
    encoding="utf-8"
)

print("Fotograf hazir:", path)
print("SelinBot V4.0 basariyla tamamlandi.")
