
import os
import random
import base64
import requests
from io import BytesIO
from pathlib import Path
from PIL import Image
from datetime import datetime
from zoneinfo import ZoneInfo

API_KEY = os.environ["POLLINATIONS_API_KEY"]

API_URL = "https://gen.pollinations.ai/v1/images/edits"
MODEL = "black-forest-labs/flux.2-klein-4b"

REFERENCE = Path("selin.jpg")
CONTENT = Path("content")
CONTENT.mkdir(exist_ok=True)

now = datetime.now(ZoneInfo("Europe/Istanbul"))
today = now.strftime("%Y-%m-%d")

event = os.getenv("GITHUB_EVENT_NAME", "")
schedule = os.getenv("BOT_SCHEDULE", "")
forced = os.getenv("FORCE_CATEGORY", "").strip().lower()

# Kategori secimi

if forced in ("sports", "lifestyle"):
    category = forced
elif forced == "random":
    category = random.choice(["sports", "lifestyle"])
elif schedule.startswith("0 5 "):
    category = "sports"
elif schedule.startswith("0 15 "):
    category = "lifestyle"
else:
    category = "sports" if now.hour < 12 else "lifestyle"

print("SelinBot V5.2")
print("Kategori:", category)

# Dosya isimleri

if event == "workflow_dispatch":
    stamp = now.strftime("%H%M%S_%f")
    filename = f"{today}_{category}_test_{stamp}"
else:
    filename = f"{today}_{category}"

output = CONTENT / f"{filename}.jpg"
caption_file = CONTENT / f"{filename}.txt"

if output.exists():
    print("Bugunun fotografi zaten mevcut.")
    raise SystemExit(0)

if not REFERENCE.exists():
    raise SystemExit("selin.jpg bulunamadi.")

# Spor mekanlari

sports_locations = [
    "modern gym in Istanbul",
    "outdoor fitness park in Istanbul",
    "running track in a green park",
    "Bosphorus seaside jogging path",
    "bright pilates studio",
    "gym near large windows",
    "outdoor basketball court",
    "modern fitness studio"
]

sports_outfits = [
    "black leggings and white sports shirt",
    "grey leggings and black sports top",
    "navy tracksuit and white sneakers",
    "beige sports outfit and running shoes",
    "dark green leggings and white sweatshirt",
    "black joggers and oversized sports shirt"
]

sports_actions = [
    "resting after a workout",
    "holding a water bottle",
    "walking casually after exercise",
    "stretching naturally",
    "preparing for a workout",
    "sitting on a gym bench",
    "taking a break after jogging"
]

# Gunluk yasam mekanlari

lifestyle_locations = [
    "cozy coffee shop in Istanbul",
    "Bosphorus waterfront",
    "Kadikoy streets",
    "Besiktas neighborhood",
    "quiet Istanbul bookstore",
    "modern shopping center",
    "green city park",
    "small outdoor cafe",
    "Istanbul ferry deck",
    "historic streets of Galata"
]

lifestyle_outfits = [
    "blue jeans and white shirt",
    "black trousers and beige sweater",
    "casual jeans and oversized hoodie",
    "cream cardigan and dark jeans",
    "brown jacket and white sneakers",
    "black coat and casual trousers",
    "simple everyday streetwear"
]

lifestyle_actions = [
    "drinking coffee",
    "walking naturally",
    "looking at the scenery",
    "reading a book",
    "sitting casually",
    "holding a takeaway coffee",
    "looking through a shop window",
    "enjoying a quiet afternoon"
]

# Rastgele sahne

if category == "sports":
    location = random.choice(sports_locations)
    outfit = random.choice(sports_outfits)
    action = random.choice(sports_actions)
else:
    location = random.choice(lifestyle_locations)
    outfit = random.choice(lifestyle_outfits)
    action = random.choice(lifestyle_actions)

lighting = random.choice([
    "natural daylight",
    "soft overcast daylight",
    "warm natural sunlight",
    "realistic ambient lighting"
])

angle = random.choice([
    "natural eye level photograph",
    "casual three quarter angle",
    "wide environmental photograph",
    "candid full body photograph"
])

# Fotograf promptu

prompt = f"""
Create a photorealistic image of the same fictional
23-year-old adult virtual influencer from the reference.

Preserve her facial identity, brunette hair,
facial proportions and consistent appearance.

Location: {location}
Clothing: {outfit}
Activity: {action}
Lighting: {lighting}
Camera angle: {angle}

Natural everyday smartphone photography.
Shot using a 24mm wide angle smartphone camera.

The environment is an important part of the image.
The person occupies approximately 30 to 50 percent
of the composition.

Deep depth of field.
Sharp detailed background.
Realistic surroundings.
Natural skin texture.
Natural body proportions.
Realistic hands.
Relaxed facial expression.
Authentic casual posture.
Subtle natural imperfections.
Realistic shadows and reflections.

No portrait mode.
No artificial background blur.
No bokeh.
No beauty filter.
No plastic skin.
No excessive makeup.
No exaggerated body proportions.
No studio photography.
No watermark.
No text overlay.

Vertical 3:4 composition.
"""

seed = random.randint(1, 2147483647)

print("Mekan:", location)
print("Kiyafet:", outfit)
print("Aktivite:", action)
print("Seed:", seed)

# Pollinations fotograf uretimi

headers = {
    "Authorization": f"Bearer {API_KEY}"
}

data = {
    "model": MODEL,
    "prompt": prompt,
    "size": "768x1024",
    "n": "1",
    "seed": str(seed),
    "response_format": "b64_json"
}

print("Fotograf uretiliyor...")

with REFERENCE.open("rb") as ref:
    files = {
        "image": ("selin.jpg", ref, "image/jpeg")
    }

    response = requests.post(
        API_URL,
        headers=headers,
        data=data,
        files=files,
        timeout=300
    )

if not response.ok:
    print("API hatasi:", response.status_code)
    print(response.text.replace(API_KEY, "***"))
    raise SystemExit(1)

try:
    result = response.json()
    encoded = result["data"][0]["b64_json"]
    image_bytes = base64.b64decode(encoded)

    image = Image.open(BytesIO(image_bytes))
    image = image.convert("RGB")

    image.save(
        output,
        format="JPEG",
        quality=95
    )

except Exception as error:
    print("Gorsel kaydetme hatasi:", error)
    raise SystemExit(1)

# Instagram aciklamalari

sports_captions = [
    "Bugün de kendim için bir adım daha. 💪",
    "Küçük adımlar büyük değişimler getirir. ✨",
    "Günün en enerjik zamanı. 🏋️",
    "Biraz hareket biraz motivasyon. 🌿",
    "Her gün biraz daha güçlü. 🤍",
    "Kendine ayırdığın zaman değerlidir.",
    "Enerjini kendine sakla. ⚡",
    "Disiplin ve motivasyon. 🖤",
    "Güzel bir başlangıç. 🌸",
    "Hareketin verdiği enerji. 💫"
]

lifestyle_captions = [
    "İstanbul'un en güzel anlarından biri. 🤍",
    "Küçük mutluluklar büyük anılar. ☕",
    "Bugünden güzel bir kare. ✨",
    "Hayatın sakin anları. 🌸",
    "Biraz kahve biraz İstanbul. 🌿",
    "Günün en güzel molası. 🤎",
    "Anın tadını çıkarmak. 🦋",
    "Sade ve güzel. 🤍",
    "Biraz huzur. 🌷",
    "Güzel detaylar. 💫",
    "İstanbul'un renkleri. 🍂",
    "Kendime küçük bir mola. ☕"
]

if category == "sports":
    caption = random.choice(sports_captions)
    hashtags = (
        "#fitness #spor #gym #workout #istanbul"
    )
else:
    caption = random.choice(lifestyle_captions)
    hashtags = (
        "#istanbul #lifestyle #daily #style #keşfet"
    )

caption += "\n\n" + hashtags

caption_file.write_text(
    caption,
    encoding="utf-8"
)

print("SELINBOT V5.2 BASARILI")
print("Kategori:", category)
print("Fotograf:", output)
print("Aciklama:", caption_file)
