import os
import random
import requests
from urllib.parse import quote
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image
from io import BytesIO

print("SelinBot V3.1 baslatildi.")

API = "https://gen.pollinations.ai"
KEY = os.getenv("POLLINATIONS_API_KEY")

if not KEY:
    raise RuntimeError("API anahtari bulunamadi.")

headers = {
    "Authorization": f"Bearer {KEY}"
}

response = requests.get(
    f"{API}/image/models",
    headers=headers,
    params={"free": "true"},
    timeout=30
)

response.raise_for_status()

catalog = response.json()

if isinstance(catalog, dict):
    catalog = catalog.get("data", [])

print("Ucretsiz model listesi:", catalog)

models = []

for item in catalog:
    if not isinstance(item, dict):
        continue

    modalities = item.get("output_modalities", [])

    if "image" not in modalities:
        continue

    model_id = item.get("id") or item.get("name")

    if model_id:
        models.append(model_id)

if not models:
    raise RuntimeError(
        "API ucretsiz fotograf modeli dondurmedi."
    )

model = models[0]

print("Secilen model:", model)

scenes = [
    "performing bodyweight squats",
    "running on a treadmill",
    "doing dumbbell exercises",
    "stretching on a yoga mat",
    "performing lunges"
]

outfits = [
    "black leggings and white sports top",
    "grey fitness outfit",
    "navy blue sportswear",
    "pink sports top and black leggings"
]

prompt = f"""
Photorealistic fictional virtual fitness influencer,
23 year old adult woman,
long dark brown hair, brown eyes,
athletic physique, natural facial features,
{random.choice(scenes)},
wearing {random.choice(outfits)},
modern gym, realistic anatomy,
natural lighting, professional photography,
vertical Instagram fitness photograph.
"""

print("Fotograf uretiliyor...")

response = requests.get(
    f"{API}/image/{quote(prompt, safe='')}",
    headers=headers,
    params={
        "model": model,
        "width": 768,
        "height": 1024,
        "seed": random.randint(1, 999999999)
    },
    timeout=240
)

if response.status_code != 200:
    print("API Error:", response.text[:1500])
    response.raise_for_status()

image = Image.open(BytesIO(response.content))
image = image.convert("RGB")

os.makedirs("content", exist_ok=True)

date = datetime.now(
    ZoneInfo("Europe/Istanbul")
).strftime("%Y-%m-%d")

path = f"content/{date}_sport.jpg"

image.save(path, quality=95)

print("Fotograf hazir:", path)
print("SelinBot basariyla tamamlandi.")
