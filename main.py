
import random
import json
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

CHARACTER = {
    "name": "Selin Akyuz",
    "age": 23,
    "hair": "long brunette hair",
    "type": "virtual influencer"
}

SPORTS = [
    "Gym mirror selfie",
    "Morning outdoor running",
    "Pilates studio",
    "Yoga session",
    "Fitness workout"
]

OUTFITS = [
    "Black sportswear",
    "Grey leggings and white sports top",
    "Blue fitness outfit",
    "Pink sportswear",
    "Oversized sweatshirt"
]

def main():
    now = datetime.now(ZoneInfo("Europe/Istanbul"))

    content = {
        "character": CHARACTER,
        "date": now.strftime("%Y-%m-%d"),
        "scene": random.choice(SPORTS),
        "outfit": random.choice(OUTFITS),
        "format": "reels" if now.weekday() == 6 else "photo",
        "caption": "Gune sporla baslamak! 💪",
        "hashtags": [
            "#fitness", "#spor", "#motivasyon",
            "#virtualinfluencer"
        ]
    }

    folder = Path("content")
    folder.mkdir(exist_ok=True)

    path = folder / f"{content['date']}.json"
    path.write_text(
        json.dumps(content, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print(json.dumps(content, indent=4))

if __name__ == "__main__":
    main()
