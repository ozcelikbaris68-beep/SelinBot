
import os
import random
import base64
import requests
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image
from io import BytesIO

VERSION = "4.3"

print(f"SelinBot V{VERSION} baslatildi.")

KEY = os.getenv("POLLINATIONS_API_KEY")
API = "https://gen.pollinations.ai"
MODEL = "black-forest-labs/flux.2-klein-4b"

if not KEY:
    raise RuntimeError("API anahtari bulunamadi.")

if not Path("selin.jpg").is_file():
    raise RuntimeError("selin.jpg bulunamadi.")

now = datetime.now(ZoneInfo("Europe/Istanbul"))
date = now.strftime("%Y-%m-%d")

event = os.getenv("GITHUB_EVENT_NAME", "")
schedule = os.getenv("BOT_SCHEDULE", "")

if event == "schedule" and schedule == "0 5 * * *":
    category = "sport"
elif event == "schedule" and schedule == "0 15 * * *":
    category = "lifestyle"
else:
    category = "sport" if now.hour < 15 else "lifestyle"

os.makedirs("content", exist_ok=True)

path = Path(f"content/{date}_{category}.jpg")

# Bakiye koruma sistemi
if path.exists() and event != "workflow_dispatch":
    print("Bugunun fotografi zaten mevcut.")
    print("Bakiye korunuyor.")
    raise SystemExit(0)

# Manuel testlerde eski fotografi koru
if event == "workflow_dispatch":
    timestamp = now.strftime("%H%M%S")
    path = Path(
        f"content/{date}_{category}_test_{timestamp}.jpg"
    )
    print("Manuel test modu aktif.")

sport_scenes = [
    "resting on a gym bench after exercise",
    "standing beside a treadmill",
    "walking outdoors in sportswear",
    "stretching naturally on a yoga mat",
    "relaxing after a workout",
    "standing beside a gym window",
    "walking along the seaside",
    "sitting in a fitness studio"
]

life_scenes = [
    "sitting outside a neighborhood cafe",
    "walking along an Istanbul street",
    "relaxing on a sofa at home",
    "sitting on a park bench",
    "standing beside an apartment window",
    "walking along the Bosphorus",
    "sitting on a balcony",
    "walking through a shopping center",
    "sitting in a cozy coffee shop",
    "standing in a quiet garden"
]

sport_outfits = [
    "black leggings and oversized white t-shirt",
    "grey comfortable fitness outfit",
    "navy blue sportswear",
    "pink sports top and black leggings",
    "black tracksuit",
    "white sports top and grey leggings"
]

life_outfits = [
    "white t-shirt and blue jeans",
    "black casual dress",
    "beige sweater and jeans",
    "oversized sweatshirt and jeans",
    "denim jacket and black trousers",
    "cream cardigan and casual trousers",
    "black t-shirt and blue jeans",
    "light blue casual shirt",
    "brown sweater and black jeans"
]

hair_styles = [
    "natural loose brunette hair",
    "casual ponytail",
    "slightly wavy loose hair",
    "relaxed low ponytail",
    "natural straight hair"
]

expressions = [
    "gentle natural smile",
    "relaxed neutral expression",
    "looking casually to the side",
    "subtle cheerful expression",
    "natural thoughtful expression"
]

camera_angles = [
    "eye-level portrait",
    "slightly angled portrait",
    "casual waist-up composition",
    "natural three-quarter portrait",
    "relaxed seated portrait",
    "casual smartphone portrait"
]

lighting = [
    "soft overcast daylight",
    "ordinary ambient daylight",
    "natural indirect light",
    "soft afternoon sunlight"
]

if category == "sport":
    scene = random.choice(sport_scenes)
    outfit = random.choice(sport_outfits)
else:
    scene = random.choice(life_scenes)
    outfit = random.choice(life_outfits)

hair = random.choice(hair_styles)
expression = random.choice(expressions)
camera = random.choice(camera_angles)
light = random.choice(lighting)

prompt = f"""
Create a photorealistic lifestyle photograph
of the fictional adult virtual influencer
shown in the reference image.

Preserve her recognizable facial identity,
eye shape, nose, lips, freckles, brown eyes
and natural facial proportions.

Scene: {scene}.
Clothing: {outfit}.
Hair: {hair}.
Expression: {expression}.
Camera: {camera}.
Lighting: {light}.

Natural everyday lifestyle photography.
Relaxed body language and believable posture.
Natural skin texture and realistic pores.
Detailed individual hair strands.
Anatomically accurate hands and fingers.
Realistic clothing folds and fabric texture.
Natural human proportions.
Believable everyday surroundings.
Balanced exposure and natural colors.
Moderate depth of field.
Casual smartphone camera composition.

Avoid distorted anatomy, extra fingers,
extra limbs, plastic skin, glossy rendering,
excessive retouching, unnatural poses,
artificial studio lighting and excessive blur.

Vertical 3:4 composition.
"""

buffer = BytesIO()

with Image.open("selin.jpg") as reference:
    reference.convert("RGB").save(
        buffer,
        format="JPEG",
        quality=95
    )

buffer.seek(0)

headers = {
    "Authorization": f"Bearer {KEY}"
}

print("Kategori:", category)
print("Sahne:", scene)
print("Kombin:", outfit)
print("Sac:", hair)
print("Kamera:", camera)
print("Model:", MODEL)
print("Tek uretim istegi gonderiliyor...")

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
        "seed": str(
            random.randint(1, 999999999)
        )
    },
    timeout=240
)

if response.status_code != 200:
    print("API Error:", response.text[:1500])
    print("Otomatik tekrar yapilmayacak.")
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
    raise RuntimeError("Fotograf verisi bulunamadi.")

image = Image.open(BytesIO(raw)).convert("RGB")

temp_path = path.with_suffix(".tmp")

image.save(
    temp_path,
    format="JPEG",
    quality=95
)

temp_path.replace(path)

sport_captions = [
    "Bugün de kendime zaman ayırdım. 💪",
    "Küçük adımlar, büyük hedefler.",
    "Güne hareketle başlamak.",
    "Bugünün enerjisi.",
    "Kendimin daha iyi bir versiyonu."
]

life_captions = [
    "Hayatın küçük güzellikleri. 🤍",
    "Bugünden bir kare.",
    "Biraz huzur, biraz kahve.",
    "Kendime ayırdığım zaman.",
    "Güzel anılar biriktiriyorum."
]

if category == "sport":
    caption = random.choice(sport_captions)
    hashtags = "#fitness #sport #virtualinfluencer"
else:
    caption = random.choice(life_captions)
    hashtags = "#lifestyle #istanbul #virtualinfluencer"

caption += (
    "\n\nSanal influencer | AI-generated\n"
    + hashtags
)

path.with_suffix(".txt").write_text(
    caption,
    encoding="utf-8"
)

print("==============================")
print("FOTOGRAF BASARIYLA URETILDI")
print("DOSYA:", path)
print("==============================")
