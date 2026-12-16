import os
import random
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from huggingface_hub import InferenceClient

client = InferenceClient(
    provider="fal-ai",
    api_key=os.environ["HF_TOKEN"]
)

scenes = [
    "morning gym workout",
    "pilates studio",
    "outdoor morning jogging",
    "yoga studio",
    "fitness mirror selfie"
]

prompt = f"""
Photorealistic fictional virtual influencer,
23 year old adult woman,
long chestnut brown hair,
brown eyes, natural makeup,
athletic sportswear,
{random.choice(scenes)},
natural lighting, smartphone photography,
realistic skin texture, high quality.
"""

image = client.text_to_image(
    prompt,
    model="black-forest-labs/FLUX.1-schnell",
    width=768,
    height=1024
)

folder = Path("content")
folder.mkdir(exist_ok=True)

date = datetime.now(
    ZoneInfo("Europe/Istanbul")
).strftime("%Y-%m-%d")

image.save(folder / f"{date}_sport.png")

print("Fotograf basariyla olusturuldu!")
