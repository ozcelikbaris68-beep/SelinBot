
import os
import time
import random
import requests
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

API = "https://aihorde.net/api/v2"
KEY = os.environ["HORDE_API_KEY"].strip()

headers = {
    "apikey": KEY,
    "Client-Agent": "SelinBot:1.2",
    "Content-Type": "application/json"
}

scenes = [
    "gym mirror selfie",
    "morning running",
    "pilates studio",
    "yoga session",
    "fitness workout"
]

outfits = [
    "black sportswear",
    "pink sportswear",
    "grey sportswear",
    "blue sportswear"
]

prompt = (
    "Photorealistic fictional virtual influencer, "
    "23 year old adult woman, "
    "long brunette hair, brown eyes, "
    "natural makeup, realistic skin, "
    f"{random.choice(scenes)}, "
    f"{random.choice(outfits)}, "
    "natural lighting, high quality photography"
    " ### blurry, bad anatomy, deformed face"
)

payload = {
    "prompt": prompt,
    "params": {
        "width": 512,
        "height": 512,
        "steps": 15,
        "sampler_name": "k_euler",
        "cfg_scale": 7,
        "n": 1
    },
    "nsfw": False,
    "r2": True
}

def check(response):
    if not response.ok:
        print("API Error:", response.text.replace(
            KEY, "[GIZLI]"
        )[:1500])
        response.raise_for_status()

    return response.json()

print("SelinBot V1.2 baslatildi.")

data = check(requests.post(
    f"{API}/generate/async",
    json=payload,
    headers=headers,
    timeout=60
))

job_id = data["id"]

print("Fotograf siraya alindi.")

for attempt in range(120):
    time.sleep(15)

    status = check(requests.get(
        f"{API}/generate/check/{job_id}",
        timeout=30
    ))

    if status.get("faulted"):
        raise RuntimeError("Uretim basarisiz.")

    if status.get("done"):
        break

    print(
        "Bekleniyor...",
        "Sira:", status.get("queue_position"),
        "Sure:", status.get("wait_time")
    )

else:
    raise TimeoutError("Bekleme suresi doldu.")

data = check(requests.get(
    f"{API}/generate/status/{job_id}",
    timeout=60
))

image_url = data["generations"][0]["img"]

image = requests.get(image_url, timeout=60)
image.raise_for_status()

folder = Path("content")
folder.mkdir(exist_ok=True)

date = datetime.now(
    ZoneInfo("Europe/Istanbul")
).strftime("%Y-%m-%d")

path = folder / f"{date}_sport.webp"
path.write_bytes(image.content)

print("BASARILI:", path)
