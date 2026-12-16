import os
import requests
import json

key = os.environ["POLLINATIONS_API_KEY"]

for category in ["image", "video"]:
    for free in [True, False]:
        params = {"category": category}

        if free:
            params["free"] = "true"

        r = requests.get(
            "https://gen.pollinations.ai/v1/models",
            headers={
                "Authorization": f"Bearer {key}"
            },
            params=params,
            timeout=30
        )

        print("\nKategori:", category)
        print("Ucretsiz filtre:", free)
        print("HTTP:", r.status_code)

        try:
            print(json.dumps(r.json(), indent=2))
        except ValueError:
            print(r.text)
