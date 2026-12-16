import os
import random
import requests
import fal_client
from datetime import datetime
from zoneinfo import ZoneInfo

print("SelinBot V2.0 baslatildi.")

if not os.getenv("FAL_KEY"):
    raise RuntimeError("FAL_KEY bulunamadi.")

scenes = [
    "doing squats at a modern gym",
    "running on a treadmill",
    "doing dumbbell exercises",
    "stretching on a yoga mat",
    "doing lunges at a fitness studio"
]

outfits = [
    "black leggings and white sports top",
    "grey sports outfit",
    "navy blue fitness outfit",
    "pink sports top and black leggings"
]

prompt = f"""
Photorealistic fictional virtual influencer,
23 year old adult woman,
long dark brown hair, brown eyes,
natural face, athletic physique,
{random.choice(scenes)},
wearing {random.choice(outfits)},
realistic anatomy, natural lighting,
professional fitness photography,
high detail, vertical Instagram photo.
"""

print("Fotograf uretiliyor...")

result = fal_client.subscribe(
    "fal-ai/flux/schnell",
    arguments={
        "prompt": prompt,
        "image_size": {
            "width": 768,
            "height": 1024
        },
        "num_inference_steps": 4,
        "num_images": 1,
        "enable_safety_checker": True,
        "output_format": "jpeg"
    }
)

url = result["images"][0]["url"]

response = requests.get(url, timeout=60)
response.raise_for_status()

os.makedirs("content", exist_ok=True)

date = datetime.now(
    ZoneInfo("Europe/Istanbul")
).strftime("%Y-%m-%d")

path = f"content/{date}_sport.jpg"

with open(path, "wb") as f:
    f.write(response.content)

print("Fotograf hazir:", path)
print("SelinBot basariyla tamamlandi.")
