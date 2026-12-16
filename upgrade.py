
from pathlib import Path

path = Path("selinbot.py")
code = path.read_text(encoding="utf-8")

start = code.index("def generate_video_clip(")
end = code.index("def instagram_request(", start)

new_code = '''
def generate_video_clip(
    image_url, movement, destination
):

    prompt = f"""
Use the supplied reference image as the
exact starting frame of the video.

Animate the same fictional adult character.

Movement: {movement}

Preserve the exact facial identity.
Preserve eyes, nose, lips and jawline.
Preserve brunette hairstyle and hair color.
Preserve skin tone and body proportions.
Preserve clothing and surroundings.

Keep her face visible throughout the video.

Natural subtle human movement.
Realistic blinking and breathing.
Natural smartphone footage.
Stable camera.
Consistent facial identity.
Realistic lighting.
Sharp detailed background.

No different person.
No face replacement.
No identity change.
No hairstyle change.
No clothing change.
No camera cuts.
No scene transitions.
No exaggerated movement.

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
            "seed": 424242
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
            "API video yerine JSON dondurdu."
        )

    destination.write_bytes(response.content)


def generate_reel(destination):

    print("V6.3 KARAKTER KORUMA SISTEMI")

    reference_folder = Path("reels/references")
    reference_folder.mkdir(
        parents=True, exist_ok=True
    )

    reference = reference_folder / (
        f"{stamp}_{category}_start.jpg"
    )

    # Orijinal selin.jpg kullanilarak
    # kategoriye uygun yeni fotograf uretilir.

    if not reference.exists():
        generate_photo(reference)

    save_to_github(
        [reference],
        "V6.3 original character reference"
    )

    image_url = public_url(reference)

    if category == "sports":

        scenes = [
            "Gentle breathing and natural blinking",
            "Slow relaxed shoulder and arm movement",
            "Subtle fitness stretching and smiling"
        ]

    else:

        scenes = [
            "Gentle breathing and natural blinking",
            "Slow natural head and hand movement",
            "Relaxed posture and subtle smiling"
        ]

    with tempfile.TemporaryDirectory() as temp:

        temp = Path(temp)
        clips = []

        for index, movement in enumerate(
            scenes, start=1
        ):

            print(
                f"Sahne {index}/3 uretiliyor...",
                flush=True
            )

            raw = temp / f"raw_{index}.mp4"
            clip = temp / f"clip_{index}.mp4"

            generate_video_clip(
                image_url,
                movement,
                raw
            )

            subprocess.run([
                "ffmpeg",
                "-y",
                "-i", str(raw),
                "-vf",
                "scale=720:1280:"
                "force_original_aspect_ratio=increase,"
                "crop=720:1280,"
                "setsar=1,fps=30,"
                "tpad=stop_mode=clone:stop_duration=5",
                "-t", "5",
                "-c:v", "libx264",
                "-preset", "fast",
                "-crf", "20",
                "-pix_fmt", "yuv420p",
                "-an",
                "-movflags", "+faststart",
                str(clip)
            ], check=True)

            clips.append(clip)

            # Sonraki sahne onceki sahnenin
            # son karesinden devam eder.

            if index < len(scenes):

                next_reference = reference_folder / (
                    f"{stamp}_{category}_frame_{index}.jpg"
                )

                subprocess.run([
                    "ffmpeg",
                    "-y",
                    "-ss", "4.9",
                    "-i", str(clip),
                    "-frames:v", "1",
                    "-q:v", "2",
                    str(next_reference)
                ], check=True)

                if not next_reference.exists():
                    raise RuntimeError(
                        "Son kare alinamadi."
                    )

                save_to_github(
                    [next_reference],
                    f"V6.3 scene {index} reference"
                )

                image_url = public_url(
                    next_reference
                )

                print(
                    "Sonraki sahne referansi hazir."
                )

        concat_file = temp / "concat.txt"

        concat_file.write_text(
            "\\\\n".join(
                f"file '{clip.resolve()}'"
                for clip in clips
            ).replace("\\\\n", "\\n"),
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

    print("V6.3 REELS HAZIR.")
    print("Video suresi:", duration)


'''

updated = code[:start] + new_code + code[end:]
updated = updated.replace("V6.2", "V6.3")

compile(updated, "selinbot.py", "exec")

path.write_text(updated, encoding="utf-8")

print("SELINBOT V6.3 GUNCELLEMESI BASARILI!")
 
