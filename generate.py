
import os
import random
import base64
import requests
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image
from io import BytesIO

VERSION = "4.4"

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

# Otomatik uretimde bakiye koruma
if path.exists() and event != "workflow_dispatch":
    print("Bugunun fotografi zaten mevcut.")
    print("Bakiye korunuyor.")
    raise SystemExit(0)

# Gunde en fazla bir manuel test
if event == "workflow_dispatch":
    existing_tests = list(
        Path("content").glob(
            f"{date}_*_test_*.jpg"
        )
    )

    if existing_tests:
        print("Bugun zaten manuel test yapildi.")
        print("Mevcut test:", existing_tests[-1])
        raise SystemExit(0)

    timestamp = now.strftime("%H%M%S")

    path = Path(
        f"content/{date}_{category}_test_{timestamp}.jpg"
    )

    print("Manuel test modu aktif.")

sport_scenes = [
    "walking on a treadmill at an ordinary gym",
    "resting on a gym bench after exercise",
    "stretching on a yoga mat",
    "walking outdoors in a public park",
    "standing next to exercise equipment",
    "walking along the seaside in sportswear",
    "doing light exercises in a fitness studio",
    "walking on an outdoor running track"
]

life_scenes = [
    "walking along an Istanbul street",
    "sitting outside a neighborhood cafe",
    "walking along the Bosphorus",
    "sitting on a public park bench",
    "walking through a shopping center",
    "standing beside a seaside railing",
    "relaxing on a sofa at home",
    "walking through a quiet residential street",
    "sitting at an outdoor cafe table",
    "walking through a public garden",
    "standing on an apartment balcony",
    "walking through a local shopping street"
]

sport_outfits = [
    "black leggings and oversized white t-shirt",
    "grey tracksuit and white sneakers",
    "navy blue sportswear",
    "pink sports top and black leggings",
    "black tracksuit and sneakers",
    "white sports top and grey leggings",
    "oversized hoodie and sports leggings"
]

life_outfits = [
    "white t-shirt and blue jeans",
    "black casual dress",
    "beige sweater and jeans",
    "oversized sweatshirt and jeans",
    "denim jacket and black trousers",
    "cream cardigan and casual trousers",
    "black t-shirt and blue jeans",
    "light blue casual shirt and jeans",
    "brown sweater and black jeans",
    "winter jacket and casual trousers"
]

hair_styles = [
    "natural loose brunette hair",
    "casual ponytail",
    "slightly wavy loose hair",
    "relaxed low ponytail",
    "natural straight hair",
    "casual hair bun"
]

expressions = [
    "gentle natural smile",
    "relaxed neutral expression",
    "looking casually to the side",
    "looking toward the surroundings",
    "natural thoughtful expression"
]

camera_angles = [
    "full body environmental photograph",
    "wide angle everyday lifestyle photograph",
    "full body photograph from three meters away",
    "wide scene showing the surroundings",
    "casual walking photograph from a distance",
    "natural seated photograph showing the environment"
]

lighting = [
    "soft overcast daylight",
    "ordinary ambient daylight",
    "natural indirect light",
    "ordinary indoor lighting"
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
Create a photorealistic everyday lifestyle image
of the fictional adult virtual influencer
shown in the reference image.

Preserve her recognizable facial identity,
brown eyes, brunette hair, freckles,
nose shape and facial proportions.

Scene: {scene}.
Clothing: {outfit}.
Hair: {hair}.
Expression: {expression}.
Camera: {camera}.
Lighting: {light}.

Show the character naturally interacting
with her surroundings.

Prioritize the entire scene instead of
the character's face.

Full body or wide environmental composition.
Include the surrounding environment.
Natural body proportions.
Relaxed everyday posture.
Realistic clothing and fabric folds.
Natural skin and hair texture.
Anatomically correct hands and fingers.
Ordinary smartphone camera perspective.
26mm equivalent wide-angle lens.
Deep depth of field.
Clear and detailed background.
Balanced natural colors.
Ordinary ambient lighting.

The character should occupy approximately
40 to 60 percent of the image height.

Do not create a close-up portrait.
Do not crop tightly around the face.
Do not use portrait mode.
No bokeh.
No excessive background blur.
No studio lighting.
No glamour photography.
No beauty filters.
No cinematic effects.
No exaggerated posing.
No distorted anatomy.
No extra fingers or limbs.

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

print("==============================")
print("SELINBOT V4.4")
print("Kategori:", category)
print("Sahne:", scene)
print("Kombin:", outfit)
print("Sac:", hair)
print("Kamera:", camera)
print("Model:", MODEL)
print("Tek uretim istegi gonderiliyor.")
print("==============================")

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
    raw = base64.b64decode(
        result["b64_json"]
    )

elif result.get("url"):
    download = requests.get(
        result["url"],
        timeout=60
    )

    download.raise_for_status()
    raw = download.content

else:
    raise RuntimeError(
        "Fotograf verisi bulunamadi."
    )

image = Image.open(
    BytesIO(raw)
).convert("RGB")

temp_path = path.with_suffix(".tmp")

image.save(
    temp_path,
    format="JPEG",
    quality=95
)

temp_path.replace(path)

sport_captions = [
    "Bugün de hareket zamanı. 💪",
    "Küçük adımlar, büyük hedefler.",
    "Güne enerjiyle başlamak.",
    "Spor zamanı.",
    "Her gün biraz daha ileri."
]

life_captions = [
    "Hayatın küçük güzellikleri. 🤍",
    "Bugünden bir kare.",
    "Biraz huzur.",
    "Günün güzel anları.",
    "Şehrin içinde küçük bir mola.",
    "İstanbul'dan bir kare."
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
