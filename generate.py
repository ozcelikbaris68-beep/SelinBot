
import os
import random
import base64
import requests
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image
from io import BytesIO

VERSION = "4.6"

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

if path.exists() and event != "workflow_dispatch":
    print("Fotograf zaten mevcut. Bakiye korunuyor.")
    raise SystemExit(0)

if event == "workflow_dispatch":
    timestamp = now.strftime("%H%M%S_%f")
    path = Path(
        f"content/{date}_{category}_test_{timestamp}.jpg"
    )
    print("Manuel test modu aktif.")

sport_scenes = [
    "walking on a treadmill in a neighborhood gym",
    "resting beside exercise equipment",
    "walking on a public running track",
    "stretching on a gym mat",
    "walking along a seaside promenade",
    "sitting on a gym bench",
    "walking through a public park",
    "doing light exercise in an ordinary gym"
]

life_scenes = [
    "walking on a residential street in Istanbul",
    "sitting at an outdoor neighborhood cafe",
    "walking beside the Bosphorus",
    "sitting on a public park bench",
    "walking through a shopping center",
    "standing beside a seaside railing",
    "sitting on a sofa in an ordinary apartment",
    "walking past neighborhood shops",
    "waiting beside a pedestrian crossing",
    "walking through a public garden",
    "sitting on an apartment balcony",
    "walking along a local shopping street",
    "standing near a ferry terminal",
    "walking through a neighborhood market"
]

sport_outfits = [
    "black leggings and oversized white t-shirt",
    "grey tracksuit and white sneakers",
    "navy blue sportswear",
    "black tracksuit and sneakers",
    "oversized hoodie and sports leggings",
    "comfortable grey sportswear"
]

life_outfits = [
    "white t-shirt and blue jeans",
    "beige sweater and jeans",
    "oversized sweatshirt and jeans",
    "denim jacket and black trousers",
    "cream cardigan and casual trousers",
    "black t-shirt and blue jeans",
    "light blue shirt and jeans",
    "brown sweater and black jeans",
    "winter jacket and casual trousers",
    "black coat and blue jeans"
]

hair_styles = [
    "natural loose brunette hair",
    "casual ponytail",
    "slightly wavy hair",
    "relaxed low ponytail",
    "natural straight hair",
    "casual hair bun"
]

camera_angles = [
    "wide environmental composition",
    "full body composition from four meters away",
    "wide street photography composition",
    "ordinary eye-level smartphone composition",
    "wide composition showing the entire location",
    "full body composition with surrounding scenery"
]

expressions = [
    "relaxed neutral expression",
    "looking toward the surroundings",
    "gentle natural smile",
    "looking casually to the side"
]

if category == "sport":
    scene = random.choice(sport_scenes)
    outfit = random.choice(sport_outfits)
else:
    scene = random.choice(life_scenes)
    outfit = random.choice(life_outfits)

hair = random.choice(hair_styles)
camera = random.choice(camera_angles)
expression = random.choice(expressions)

prompt = f"""
Create a photorealistic environmental lifestyle
image featuring the fictional adult virtual
influencer from the reference image.

Scene: {scene}.
Clothing: {outfit}.
Hair: {hair}.
Expression: {expression}.
Composition: {camera}.

Use the reference image for facial identity,
not for its background, lighting, camera angle
or composition.

The environment is the main visual subject.
The character is naturally part of the scene.

Show the surrounding architecture, furniture,
streets, objects and environmental details
where appropriate.

Use a wide environmental composition.
The character occupies approximately
30 to 50 percent of the image height.

Ordinary smartphone main camera perspective.
24mm equivalent lens.
Deep depth of field.
Sharp foreground, middle ground and background.
Clear environmental details throughout the frame.

Natural available light appropriate to the scene.
Realistic shadows and balanced exposure.
Natural skin texture.
Accurate anatomy and body proportions.
Realistic fabric and clothing folds.
Relaxed everyday body language.

Preserve the recognizable identity of the
fictional character, including brown eyes,
brunette hair and freckles.

Do not create a portrait or close-up.
No portrait mode.
No background blur.
No artificial depth of field.
No bokeh.
No shallow focus.
No cinematic lighting.
No studio lighting.
No glamour composition.
No beauty filters.
No exaggerated posing.
No artificial skin smoothing.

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
print("SELINBOT V4.6")
print("Kategori:", category)
print("Sahne:", scene)
print("Kombin:", outfit)
print("Kamera:", camera)
print("Model:", MODEL)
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
    "Hareket zamanı. 💪",
    "Küçük adımlar, büyük hedefler.",
    "Günün enerjisi.",
    "Spor zamanı."
]

life_captions = [
    "İstanbul'dan bir kare.",
    "Hayatın küçük güzellikleri.",
    "Bugünden bir kare.",
    "Şehrin içinde küçük bir mola.",
    "Biraz huzur. 🤍"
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
