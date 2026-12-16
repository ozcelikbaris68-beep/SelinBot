import os
import random
import base64
import requests
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image
from io import BytesIO

print("SelinBot V4.1 baslatildi.")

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
    "resting on a gym bench after exercise",
    "standing beside a treadmill",
    "walking outdoors in sportswear",
    "stretching naturally at the gym",
    "sitting on a yoga mat"
]

life_scenes = [
    "sitting outside a neighborhood cafe",
    "walking along a residential street",
    "sitting on a park bench",
    "standing beside an apartment window",
    "relaxing on a sofa at home",
    "walking along the seaside"
]

sport_outfits = [
    "black leggings and oversized white t-shirt",
    "grey comfortable fitness outfit",
    "navy blue sportswear",
    "pink sports top and black leggings"
]

life_outfits = [
    "white t-shirt and blue jeans",
    "black casual dress",
    "beige sweater and jeans",
    "loose shirt and casual trousers",
    "oversized sweatshirt and jeans"
]

expressions = [
    "relaxed neutral expression",
    "gentle natural smile",
    "looking casually to the side",
    "relaxed cheerful expression"
]

lighting = [
    "soft overcast daylight",
    "ordinary ambient daylight",
    "soft afternoon sunlight",
    "natural indirect light"
]

if category == "sport":
    scene = random.choice(sport_scenes)
    outfit = random.choice(sport_outfits)
else:
    scene = random.choice(life_scenes)
    outfit = random.choice(life_outfits)

expression = random.choice(expressions)
light = random.choice(lighting)

prompt = f"""
Create a photorealistic lifestyle image of the
fictional adult virtual influencer in the reference.

Preserve her recognizable facial features,
brown eyes, brunette hair and freckles.

Scene: {scene}.
Clothing: {outfit}.
Expression: {expression}.
Lighting: {light}.

Natural relaxed posture.
Realistic human proportions.
Anatomically correct hands and fingers.
Natural skin texture and visible pores.
Individual hair strands.
Realistic clothing folds and fabric texture.
Ordinary everyday surroundings.
Balanced natural colors.
Casual smartphone photography composition.

Avoid plastic skin, distorted fingers,
extra limbs, unnatural poses, excessive
skin smoothing, artificial studio lighting,
excessive background blur, glossy rendering,
beauty filters and exaggerated facial features.

Vertical 3:4 composition.
"""

os.makedirs("content", exist_ok=True)

path = Path(f"content/{date}_{category}.jpg")

buffer = BytesIO()

with Image.open("selin.jpg") as reference:
    reference.convert("RGB").save(
        buffer,
        format="JPEG"
    )

buffer.seek(0)

print("Kategori:", category)
print("Sahne:", scene)
print("Kombin:", outfit)
print("Model:", MODEL)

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
    download = requests.get(
        result["url"],
        timeout=60
    )
    download.raise_for_status()
    raw = download.content

else:
    raise RuntimeError("Fotograf bulunamadi.")

image = Image.open(BytesIO(raw)).convert("RGB")
image.save(path, quality=95)

captions = [
    "Kendime ayirdigim guzel bir gun.",
    "Kucuk anlar, guzel hatiralar.",
    "Bugunden bir kare.",
    "Hayatin sade halleri."
]

caption = random.choice(captions)

caption += (
    "\n\nSanal influencer | AI-generated"
    "\n#virtualinfluencer #lifestyle"
)

path.with_suffix(".txt").write_text(
    caption,
    encoding="utf-8"
)

print("Fotograf hazir:", path)
print("SelinBot V4.1 tamamlandi.")
