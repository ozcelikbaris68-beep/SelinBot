from pathlib import Path

path = Path("selinbot.py")
code = path.read_text(encoding="utf-8")

if "def repair_frame(" not in code:

    addition = '''
def repair_frame(lock, frame, strength):
    import cv2 as cv
    import numpy as np

    source = cv.imread(str(REFERENCE))

    def detect(image):
        h, w = image.shape[:2]
        detector = cv.FaceDetectorYN.create(
            "models/yunet.onnx",
            "",
            (w, h),
            0.85,
            0.3,
            5000
        )

        _, faces = detector.detect(image)

        if faces is None or len(faces) != 1:
            raise RuntimeError("Tek yuz gerekli.")

        return faces[0]

    try:
        lock.check(frame)
        return frame
    except RuntimeError:
        pass

    src = detect(source)
    dst = detect(frame)

    matrix, _ = cv.estimateAffinePartial2D(
        src[4:14].reshape(5, 2),
        dst[4:14].reshape(5, 2),
        method=cv.LMEDS
    )

    if matrix is None:
        raise RuntimeError("Yuz hizalanamadi.")

    h, w = frame.shape[:2]

    warped = cv.warpAffine(
        source, matrix, (w, h)
    )

    mask = np.zeros(
        source.shape[:2],
        dtype=np.uint8
    )

    x, y, fw, fh = src[:4]

    cv.ellipse(
        mask,
        (int(x + fw / 2), int(y + fh / 2)),
        (int(fw * 0.43), int(fh * 0.46)),
        0, 0, 360, 255, -1
    )

    mask = cv.warpAffine(
        mask, matrix, (w, h)
    )

    alpha = cv.GaussianBlur(
        mask, (0, 0), 5
    ).astype(np.float32) / 255

    alpha = alpha[:, :, None] * strength

    return np.clip(
        frame * (1 - alpha) + warped * alpha,
        0, 255
    ).astype(np.uint8)


def repair_video(lock, clip):
    import cv2 as cv

    try:
        lock.video(clip)
        return
    except RuntimeError as error:
        print("Face Lock:", error)

    strengths = [
        0.25, 0.35, 0.45, 0.55, 0.65,
        0.75, 0.85, 0.90, 0.95, 1.0
    ]

    for attempt, strength in enumerate(
        strengths, 1
    ):

        print(
            f"Ucretsiz yuz duzeltme {attempt}/10",
            flush=True
        )

        avi = clip.with_suffix(".repair.avi")
        mp4 = clip.with_suffix(".repair.mp4")

        cap = cv.VideoCapture(str(clip))

        writer = cv.VideoWriter(
            str(avi),
            cv.VideoWriter_fourcc(*"MJPG"),
            30,
            (720, 1280)
        )

        try:
            if not cap.isOpened():
                raise RuntimeError("Video okunamadi.")

            if not writer.isOpened():
                raise RuntimeError("Video yazilamadi.")

            while True:
                ok, frame = cap.read()

                if not ok:
                    break

                corrected = repair_frame(
                    lock, frame, strength
                )

                writer.write(corrected)

        except RuntimeError as error:
            print(error)
            continue

        finally:
            cap.release()
            writer.release()

        try:
            subprocess.run([
                "ffmpeg",
                "-v", "error",
                "-y",
                "-i", str(avi),
                "-c:v", "libx264",
                "-crf", "18",
                "-pix_fmt", "yuv420p",
                "-an",
                str(mp4)
            ], check=True)

            lock.video(mp4)

            mp4.replace(clip)

            print("YUZ DUZELTME BASARILI!")
            return

        except (
            RuntimeError,
            subprocess.CalledProcessError
        ) as error:

            print(
                "Duzeltme basarisiz:",
                error
            )

        finally:
            avi.unlink(missing_ok=True)
            mp4.unlink(missing_ok=True)

    raise RuntimeError(
        "10 ucretsiz duzeltme basarisiz."
    )


'''

    code = code.replace(
        "def generate_reel(destination):",
        addition + "def generate_reel(destination):",
        1
    )

    code = code.replace(
        "lock.video(clip)",
        "repair_video(lock, clip)"
    )

    # Duzeltme fonksiyonunun kendi kontrolunu koru.
    code = code.replace(
        "def repair_video(lock, clip):\n"
        "    import cv2 as cv\n\n"
        "    try:\n"
        "        repair_video(lock, clip)",
        "def repair_video(lock, clip):\n"
        "    import cv2 as cv\n\n"
        "    try:\n"
        "        lock.video(clip)"
    )

    code = code.replace("V6.4", "V6.5")

    compile(code, "selinbot.py", "exec")

    path.write_text(code, encoding="utf-8")

    print("V6.5 YUZ DUZELTME EKLENDI")

else:
    print("V6.5 zaten kurulu.")
