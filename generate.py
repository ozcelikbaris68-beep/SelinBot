
import os
import time
import random
import requests
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

API = "https://aihorde.net/api/v2"
KEY = os.environ["HORDE_API_KEY"]

scenes = [
    "gym mirror selfie",
    "morning outdoor running",
    "pilates studio",
    "yoga session",
    "fitness workout"
]

prompt = (
    "Photorealistic fictional virtual influencer, "
    "23 year old adult woman, long brunette hair, "
    "brown eyes, natural makeup, athletic sportswear, "
    f"{random.choice(scenes)}, "
    "natural lighting, realistic photography"
)

headers = {
    "apikey": KEY,
    "Client-Agent": "SelinBot:1.0"
}

payload = {
    "prompt": prompt,
    "params": {
        "width": 512,
        "height": 768,
        "steps": 25,
        "n": 1
    },
    "nsfw": False,
    "r2": True
}

response = requests.post(
    f"{API}/generate/async",
    json=payload,
    headers=headers,
    timeout=60
)

response.raise_for_status()
job_id = response.json()["id"]

print("Fotograf siraya alindi.")

for attempt in range(120):
    time.sleep(15)

    response = requests.get(
        f"{API}/generate/check/{job_id}",
        timeout=30
    )
    response.raise_for_status()
    status = response.json()

    if status.get("faulted"):
        raise RuntimeError("Gorsel uretimi basarisiz.")

    if status.get("done"):
        break

    print("Fotograf bekleniyor...", attempt + 1)
else:
    raise TimeoutError("Uretim zaman asimina ugradi.")

response = requests.get(
    f"{API}/generate/status/{job_id}",
    timeout=60
)
response.raise_for_status()

result = response.json()["generations"][0]
image_url = result["img"]

image = requests.get(image_url, timeout=60)
image.raise_for_status()

folder = Path("content")
folder.mkdir(exist_ok=True)

date = datetime.now(
    ZoneInfo("Europe/Istanbul")
).strftime("%Y-%m-%d")

path = folder / f"{date}_sport.webp"
path.write_bytes(image.content)

print("Fotograf kaydedildi:", path)
