
import os
import time
import random
import base64
import requests
import subprocess
import tempfile

from pathlib import Path
from io import BytesIO
from PIL import Image
from urllib.parse import quote
from datetime import datetime
from zoneinfo import ZoneInfo

# API AYARLARI

KEY = os.environ["POLLINATIONS_API_KEY"]
TOKEN = os.environ["IG_ACCESS_TOKEN"]
USER_ID = os.environ["IG_USER_ID"]
REPO = os.environ["GITHUB_REPOSITORY"]

POLLINATIONS = "https://gen.pollinations.ai"
INSTAGRAM = "https://graph.facebook.com/v27.0"

IMAGE_MODEL = "black-forest-labs/flux.2-klein-4b"
VIDEO_MODEL = "alibaba/wan-2.2-fast"

AI_HEADERS = {
    "Authorization": f"Bearer {KEY}"
}

IG_HEADERS = {
    "Authorization": f"Bearer {TOKEN}"
}

REFERENCE = Path("selin.jpg")

now = datetime.now(
    ZoneInfo("Europe/Istanbul")
)

event = os.getenv("GITHUB_EVENT_NAME", "")
schedule = os.getenv("BOT_SCHEDULE", "")

# ICERIK SECIMI

if event == "workflow_dispatch":

    content_type = os.getenv(
        "CONTENT_TYPE", "photo"
    )

    category = os.getenv(
        "CATEGORY", "sports"
    )

elif schedule == "0 17 * * 0":

    content_type = "reels"
    category = "sports"

elif schedule == "0 5 * * *":

    content_type = "photo"
    category = "sports"

else:

    content_type = "photo"
    category = "lifestyle"

if content_type not in ("photo", "reels"):
    raise SystemExit("Gecersiz icerik turu.")

if category not in ("sports", "lifestyle"):
    raise SystemExit("Gecersiz kategori.")

print("SELINBOT V6.4")
print("Icerik:", content_type)
print("Kategori:", category)

# DOSYA AYARLARI

folder = Path(
    "content" if content_type == "photo"
    else "reels"
)

folder.mkdir(exist_ok=True)

if event == "workflow_dispatch":

    stamp = now.strftime(
        "%Y-%m-%d_%H%M%S_%f"
    )

else:

    stamp = now.strftime("%Y-%m-%d")

filename = f"{stamp}_{category}"

extension = (
    ".jpg" if content_type == "photo"
    else ".mp4"
)

output = folder / (filename + extension)
caption_file = output.with_suffix(".txt")
marker = output.with_suffix(".published")
container_file = output.with_suffix(".container")

if marker.exists():
    raise SystemExit("Bu icerik zaten paylasilmis.")

# SPOR AYARLARI

sports_locations = [
    "modern Istanbul gym",
    "outdoor fitness park",
    "Bosphorus jogging path",
    "bright pilates studio",
    "modern fitness center",
    "green running track"
]

sports_outfits = [
    "black leggings and white sports shirt",
    "grey leggings and black sports top",
    "navy tracksuit and white sneakers",
    "beige sports outfit",
    "black joggers and oversized shirt",
    "dark green leggings and white sweatshirt"
]

sports_actions = [
    "holding a water bottle",
    "resting after exercise",
    "stretching naturally",
    "walking after a workout",
    "preparing for exercise"
]

# HAYAT AYARLARI

lifestyle_locations = [
    "cozy Istanbul coffee shop",
    "Bosphorus waterfront",
    "Kadikoy streets",
    "Besiktas neighborhood",
    "quiet bookstore",
    "historic Galata streets",
    "Istanbul ferry deck",
    "green city park"
]

lifestyle_outfits = [
    "blue jeans and white shirt",
    "black trousers and beige sweater",
    "casual jeans and oversized hoodie",
    "cream cardigan and dark jeans",
    "brown jacket and white sneakers",
    "simple everyday streetwear"
]

lifestyle_actions = [
    "drinking coffee",
    "walking naturally",
    "looking at the scenery",
    "reading a book",
    "holding a takeaway coffee",
    "sitting casually"
]

# SAHNE SECIMI

if category == "sports":

    location = random.choice(sports_locations)
    outfit = random.choice(sports_outfits)
    action = random.choice(sports_actions)

else:

    location = random.choice(lifestyle_locations)
    outfit = random.choice(lifestyle_outfits)
    action = random.choice(lifestyle_actions)

# ACIKLAMALAR

sports_captions = [
    "Küçük adımlar büyük değişimler getirir. 💪",
    "Biraz hareket biraz motivasyon. 🌿",
    "Her gün biraz daha güçlü. 🤍",
    "Enerjini yüksek tut. ✨",
    "Disiplin ve motivasyon. 🖤",
    "Günün en enerjik zamanı. ⚡"
]

lifestyle_captions = [
    "İstanbul'un güzel detayları. 🤍",
    "Küçük mutluluklar büyük anılar. ☕",
    "Bugünden güzel bir kare. ✨",
    "Hayatın sakin anları. 🌸",
    "Biraz kahve biraz İstanbul. 🌿",
    "Anın tadını çıkarmak. 🦋"
]

if category == "sports":

    caption = random.choice(sports_captions)
    hashtags = "#fitness #spor #workout #istanbul"

else:

    caption = random.choice(lifestyle_captions)
    hashtags = "#istanbul #lifestyle #daily #style"

if content_type == "reels":
    hashtags += " #reels"

caption += "\n\n" + hashtags

# GUVENLI API KONTROLU

def check_response(response):

    if not response.ok:

        message = response.text
        message = message.replace(KEY, "***")
        message = message.replace(TOKEN, "***")

        raise RuntimeError(
            f"HTTP {response.status_code}: "
            f"{message[:2000]}"
        )

    return response

# GITHUB KAYIT

def save_to_github(paths, message):

    subprocess.run([
        "git", "config", "user.name",
        "SelinBot"
    ], check=True)

    subprocess.run([
        "git", "config", "user.email",
        "bot@selinbot.local"
    ], check=True)

    subprocess.run(
        ["git", "add", "--"] +
        [str(path) for path in paths],
        check=True
    )

    changed = subprocess.run([
        "git", "diff", "--cached", "--quiet"
    ]).returncode

    if changed == 1:

        subprocess.run([
            "git", "commit", "-m", message
        ], check=True)

    elif changed != 0:

        raise RuntimeError("Git kontrol hatasi.")

    subprocess.run([
        "git", "push"
    ], check=True)

def public_url(path):

    sha = subprocess.check_output([
        "git", "rev-parse", "HEAD"
    ], text=True).strip()

    return (
        f"https://raw.githubusercontent.com/"
        f"{REPO}/{sha}/{quote(str(path), safe='/')}"
    )

# FOTOGRAF URETIMI

def generate_photo(destination):

    if not REFERENCE.exists():
        raise RuntimeError("selin.jpg bulunamadi.")

    prompt = f"""
Create a photorealistic photograph of the same
fictional 23-year-old adult virtual character
shown in the reference photograph.

Preserve facial identity, brunette hair,
facial proportions and consistent appearance.

Location: {location}
Clothing: {outfit}
Activity: {action}

Natural smartphone photography.
24mm wide angle smartphone camera.
Natural daylight.
Relaxed everyday posture.

The environment is an important part
of the composition.

{"Medium close-up, face clearly visible, facing camera." if content_type == "reels" else "Person occupies 30 to 50 percent of the frame."}

Deep depth of field.
Sharp detailed background.
Natural skin texture.
Realistic hands.
Natural body proportions.
Realistic shadows and reflections.

No portrait mode.
No artificial background blur.
No bokeh.
No beauty filter.
No plastic skin.
No exaggerated proportions.
No text overlay.

Vertical 3:4 photograph.
"""

    print("Fotograf uretiliyor...", flush=True)

    with REFERENCE.open("rb") as ref:

        response = requests.post(
            f"{POLLINATIONS}/v1/images/edits",
            headers=AI_HEADERS,
            data={
                "model": IMAGE_MODEL,
                "prompt": prompt,
                "size": "768x1024",
                "n": "1",
                "seed": str(random.randint(
                    1, 2147483647
                )),
                "response_format": "b64_json"
            },
            files={
                "image": (
                    "selin.jpg",
                    ref,
                    "image/jpeg"
                )
            },
            timeout=300
        )

    check_response(response)

    encoded = response.json()[
        "data"
    ][0]["b64_json"]

    image = Image.open(
        BytesIO(base64.b64decode(encoded))
    ).convert("RGB")

    image.save(
        destination,
        format="JPEG",
        quality=95
    )

    print("Fotograf hazir:", destination)

# VIDEO API

def generate_video_clip(
    image_url, movement, destination
):

    prompt = f"""
Animate the fictional adult virtual character
in the reference photograph.

Movement: {movement}

Preserve facial identity, hairstyle,
clothing and environment.

Natural human movement.
Realistic body physics.
Natural smartphone video.
Stable camera.
Consistent facial identity.
Natural lighting.
Sharp detailed background.
Smooth realistic movement.

No face distortion.
No extra limbs.
No artificial background blur.
No text overlay.

Vertical 9:16 video.
"""

    response = requests.get(
        f"{POLLINATIONS}/video/"
        f"{quote(prompt, safe='')}",
        headers={
            **AI_HEADERS,
            "Prefer": "respond-async"
        },
        params={
            "model": VIDEO_MODEL,
            "duration": 5,
            "aspectRatio": "9:16",
            "image": image_url,
            "seed": random.randint(
                1, 2147483647
            )
        },
        timeout=600
    )

    check_response(response)

    if response.status_code == 202:

        job_id = response.json()["id"]

        for attempt in range(90):

            time.sleep(10)

            job = requests.get(
                f"{POLLINATIONS}/v1/jobs/{job_id}",
                headers=AI_HEADERS,
                timeout=60
            )

            check_response(job)

            status = job.json().get("status")

            print("Video durumu:", status, flush=True)

            if status == "succeeded":

                response = requests.get(
                    f"{POLLINATIONS}/v1/jobs/"
                    f"{job_id}/result",
                    headers=AI_HEADERS,
                    timeout=120
                )

                check_response(response)
                break

            if status in (
                "failed", "cancelled", "expired"
            ):
                raise RuntimeError(
                    "Video uretimi basarisiz."
                )

        else:

            raise RuntimeError(
                "Video uretimi zaman asimi."
            )

    if "json" in response.headers.get(
        "Content-Type", ""
    ).lower():

        raise RuntimeError(
            "Video API MP4 yerine JSON dondurdu."
        )

    destination.write_bytes(response.content)

# 15 SANIYELIK REELS

class FaceLock:
    # SFace cosine similarity; conservative heuristic, not identity proof.
    def __init__(self):
        import cv2
        import numpy as np
        self.cv = cv2
        self.np = np
        self.det = cv2.FaceDetectorYN.create(
            "models/yunet.onnx", "", (320, 320), 0.85, 0.3, 5000)
        self.rec = cv2.FaceRecognizerSF.create("models/sface.onnx", "")
        self.ref = self.feature(cv2.imread(str(REFERENCE)))

    def feature(self, frame):
        if frame is None:
            raise RuntimeError("Face Lock: goruntu okunamadi.")
        h, w = frame.shape[:2]
        self.det.setInputSize((w, h))
        _, faces = self.det.detect(frame)
        if faces is None or len(faces) != 1:
            raise RuntimeError("Face Lock: tek ve net yuz gerekli.")
        if min(faces[0][2:4]) < 60:
            raise RuntimeError("Face Lock: yuz cok kucuk.")
        return self.rec.feature(self.rec.alignCrop(frame, faces[0]))

    def check(self, frame):
        score = float(self.rec.match(self.ref, self.feature(frame),
                                    self.cv.FaceRecognizerSF_FR_COSINE))
        if not self.np.isfinite(score) or score < 0.60:
            raise RuntimeError(f"Face Lock: benzerlik yetersiz ({score:.3f}).")
        return score

    def photo(self, path):
        print("Face Lock fotograf:", self.check(self.cv.imread(str(path))))

    def video(self, path):
        cap = self.cv.VideoCapture(str(path))
        scores = []
        try:
            if not cap.isOpened():
                raise RuntimeError("Face Lock: video acilamadi.")
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                scores.append(self.check(frame))
        finally:
            cap.release()
        if len(scores) < 145:
            raise RuntimeError("Face Lock: eksik video kareleri.")
        print(f"Face Lock: {len(scores)} kare, minimum {min(scores):.3f}")


def generate_reel(destination):
    lock = FaceLock()
    reference_folder = Path("reels/references")
    reference_folder.mkdir(parents=True, exist_ok=True)
    reference = reference_folder / f"{stamp}_{category}_start.jpg"
    if not reference.exists():
        generate_photo(reference)
    lock.photo(reference)
    save_to_github([reference], "V6.4 verified reference")
    image_url = public_url(reference)
    scenes = (["Gentle breathing and blinking", "Slow shoulder movement", "Subtle fitness stretching"]
              if category == "sports" else
              ["Gentle breathing and blinking", "Slow head movement", "Relaxed smile"])
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        clips = []
        for index, movement in enumerate(scenes, 1):
            raw = temp / f"raw_{index}.mp4"
            clip = temp / f"clip_{index}.mp4"
            print(f"Sahne {index}/3", flush=True)
            generate_video_clip(image_url, movement + ". Keep exact starting face visible, no cuts.", raw)
            subprocess.run(["ffmpeg", "-y", "-i", str(raw), "-vf",
                "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=5",
                "-t", "5", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", "-an", str(clip)], check=True)
            lock.video(clip)
            clips.append(clip)
            if index < len(scenes):
                next_reference = reference_folder / f"{stamp}_{category}_frame_{index}.jpg"
                subprocess.run(["ffmpeg", "-y", "-ss", "4.9", "-i", str(clip), "-frames:v", "1", "-q:v", "2", str(next_reference)], check=True)
                lock.photo(next_reference)
                save_to_github([next_reference], f"V6.4 scene {index} reference")
                image_url = public_url(next_reference)
        concat_file = temp / "concat.txt"

        concat_file.write_text(
            "\n".join(
                f"file '{clip.resolve()}'"
                for clip in clips
            ),
            encoding="utf-8"
        )

        subprocess.run([
            "ffmpeg",
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_file),
            "-c", "copy",
            "-movflags", "+faststart",
            str(destination)
        ], check=True)

    duration = float(
        subprocess.check_output([
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(destination)
        ], text=True).strip()
    )

    if not 14.9 <= duration <= 15.1:

        raise RuntimeError(
            f"Beklenmeyen video suresi: {duration}"
        )

    print("15 saniyelik Reels hazir.")

# INSTAGRAM API

def instagram_request(method, endpoint, **kwargs):

    response = requests.request(
        method,
        f"{INSTAGRAM}/{endpoint}",
        headers=IG_HEADERS,
        timeout=120,
        **kwargs
    )

    check_response(response)

    data = response.json()

    if "error" in data:

        raise RuntimeError(
            str(data).replace(TOKEN, "***")
        )

    return data

# INSTAGRAM PAYLASIMI

def publish_content():

    url = public_url(output)

    for attempt in range(6):

        response = requests.get(
            url,
            stream=True,
            timeout=30
        )

        available = response.ok
        response.close()

        if available:
            break

        time.sleep(10)

    else:

        raise RuntimeError(
            "Medya URL adresi erisilemiyor."
        )

    if container_file.exists():

        creation_id = container_file.read_text(
            encoding="utf-8"
        ).strip()

    else:

        if content_type == "reels":

            data = {
                "media_type": "REELS",
                "video_url": url,
                "caption": caption,
                "share_to_feed": "true"
            }

        else:

            data = {
                "image_url": url,
                "caption": caption
            }

        result = instagram_request(
            "POST",
            f"{USER_ID}/media",
            data=data
        )

        creation_id = result["id"]

        container_file.write_text(
            creation_id,
            encoding="utf-8"
        )

        save_to_github(
            [container_file],
            "Instagram container saved"
        )

    for attempt in range(90):

        result = instagram_request(
            "GET",
            creation_id,
            params={
                "fields": "status_code"
            }
        )

        status = result.get("status_code")

        print(
            "Instagram medya durumu:",
            status,
            flush=True
        )

        if status == "FINISHED":
            break

        if status == "PUBLISHED":

            marker.write_text(
                "already_published",
                encoding="utf-8"
            )

            save_to_github(
                [marker],
                "Instagram already published"
            )

            return

        if status in ("ERROR", "EXPIRED"):

            raise RuntimeError(
                f"Instagram medya hatasi: {status}"
            )

        time.sleep(10)

    else:

        raise RuntimeError(
            "Instagram medya zaman asimi."
        )

    published = instagram_request(
        "POST",
        f"{USER_ID}/media_publish",
        data={
            "creation_id": creation_id
        }
    )

    marker.write_text(
        published["id"],
        encoding="utf-8"
    )

    save_to_github(
        [marker],
        "SelinBot publishing successful"
    )

    print("INSTAGRAM PAYLASIM BASARILI!")
    print("Gonderi ID:", published["id"])

# ANA SISTEM

if not output.exists():

    if content_type == "photo":

        generate_photo(output)

    else:

        generate_reel(output)

if caption_file.exists():

    caption = caption_file.read_text(
        encoding="utf-8"
    )

else:

    caption_file.write_text(
        caption,
        encoding="utf-8"
    )

if content_type == "reels":
    FaceLock().video(output)

save_to_github(
    [output, caption_file],
    "SelinBot V6.4 new content"
)

publish_content()

print("SELINBOT V6.4 TAMAMLANDI!")
print("Icerik:", content_type)
print("Kategori:", category)
print("Dosya:", output)