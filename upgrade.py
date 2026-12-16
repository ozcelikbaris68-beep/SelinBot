from pathlib import Path

path = Path("selinbot.py")
code = path.read_text(encoding="utf-8")

if "# SLEEP MODE V7.3" not in code:

    code = code.replace(
        'if category not in ("sports", "lifestyle"):',
        'if category not in ("sports", "lifestyle", "sleep"):'
    )

    sleep_code = '''
# SLEEP MODE V7.3

if category == "sleep":

    location = random.choice([
        "cozy bedroom at midnight",
        "warm bedroom with bedside lamp",
        "comfortable bed with soft pillows",
        "modern bedroom with warm lighting"
    ])

    outfit = random.choice([
        "light blue cotton pajamas",
        "pink long sleeve pajamas",
        "white cotton pajama set",
        "purple cozy pajamas",
        "cream colored fluffy pajamas",
        "navy blue star patterned pajamas"
    ])

    action = random.choice([
        "reading a book before sleeping",
        "taking a sleepy goodnight selfie",
        "hugging a soft pillow",
        "drinking warm milk before bed",
        "sitting on the bed smiling naturally",
        "getting ready to sleep"
    ])

    caption = random.choice([
        "Bugunluk bu kadar, iyi geceler. 🌙",
        "Tatli ruyalar herkese. 🤍",
        "Pijamalar giyildi, uyku vakti. 💤",
        "Gecenin en huzurlu ani. ✨",
        "Yarin gorusuruz, iyi geceler. 🦋",
        "Biraz huzur, biraz uyku. 🌙"
    ])

    hashtags = "#iyigeceler #goodnight #pijama #cozy"

'''

    anchor = 'if content_type == "reels":\n    hashtags += "#reels"'

    anchor = 'if content_type == "reels":\n    hashtags += " #reels"'

    if anchor not in code:
        raise RuntimeError("Caption bolumu bulunamadi.")

    code = code.replace(
        anchor,
        sleep_code + "\n" + anchor,
        1
    )

    code = code.replace(
        "Natural daylight.",
        '{"Warm bedside lamp lighting, nighttime atmosphere." if category == "sleep" else "Natural daylight."}'
    )

    code = code.replace("V6.4", "V7.3")
    code = code.replace("V6.5", "V7.3")

    compile(code, "selinbot.py", "exec")

    path.write_text(code, encoding="utf-8")

    print("V7.3 SLEEP MODE AKTIF")

else:
    print("Sleep Mode zaten aktif.")
