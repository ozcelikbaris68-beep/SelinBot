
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
    "Client-Agent": "SelinBot:1.1",
    "Content-Type": "application/json",
    "Accept": "application/json"
}

scenes = [
    "gym mirror selfie",
    "morning outdoor running",
    "pilates studio",
    "yoga session",
    "fitness workout",
    "treadmill workout"
]

outfits = [
    "black sportswear",
    "grey fitness outfit",
    "pink sportswear",
    "blue sportswear"
]

prompt = (
    "Photorealistic fictional virtual influencer, "
    "23 year old adult woman, long brunette hair, "
    "brown eyes, natural makeup, "
    f"{random.choice(outfits)}, "
    f"{random.choice(scenes)}, "
    "natural lighting, realistic skin texture, "
    "high quality photography"
    " ### blurry, deformed, bad anatomy, "
    "extra fingers, distorted face"
)

payload = {
    "prompt": prompt,
    "params": {
        "width": 512,
        "height": 768,
        "steps": 20,
        "n": 1,
        "cfg_scale": 7
    },
    "nsfw": False,
    "r2": True
}

def check_response(response):
    print("HTTP Status:", response.status_code)

    if not response.ok:
        error = response.text[:1500]
        error = error.replace(KEY, "[GIZLI]")
        print("API Error:", error)
        response.raise_for_status()

    return response.json()

print("SelinBot V1.1 baslatildi.")

response = requests.post(
    f"{API}/generate/async",
    json=payload,
    headers=headers,
    timeout=60
)

data = check_response(response)
job_id = data["id"]

print("Fotograf siraya alindi.")

for attempt in range(120):

    time.sleep(15)

    response = requests.get(
        f"{API}/generate/check/{job_id}",
        headers=headers,
        timeout=30
    )

    status = check_response(response)

    if status.get("faulted"):
        raise RuntimeError("Uretim basarisiz.")

    if status.get("done"):
        print("Fotograf hazir!")
        break

    print(
        "Bekleniyor...",
        "Sira:", status.get("queue_position"),
        "Tahmini sure:", status.get("wait_time")
    )

else:
    raise TimeoutError("30 dakika bekleme siniri asildi.")

response = requests.get(
    f"{API}/generate/status/{job_id}",
    headers=headers,
    timeout=60
)

data = check_response(response)
generations = data.get("generations", [])

if not generations:
    raise RuntimeError("Fotograf bulunamadi.")

image_url = generations[0]["img"]

image = requests.get(image_url, timeout=60)
image.raise_for_status()

folder = Path("content")
folder.mkdir(exist_ok=True)

date = datetime.now(
    ZoneInfo("Europe/Istanbul")
).strftime("%Y-%m-%d")

path = folder / f"{date}_sport.webp"
path.write_bytes(image.content)

print("BASARILI!")
print("Fotograf kaydedildi:", path)
