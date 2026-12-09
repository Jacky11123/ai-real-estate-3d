"""
Compose Traditional Chinese labeled versions of A01-A08 from clean 4K renders,
and copy optimized web JPGs to docs/properties/farmhouse-001/images/.
"""
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CLEAN_DIR = os.path.join(BASE_DIR, "renders", "clean")
LABELED_DIR = os.path.join(BASE_DIR, "renders", "labeled")
DOCS_IMG_DIR = os.path.abspath(
    os.path.join(BASE_DIR, "..", "docs", "properties", "farmhouse-001", "images")
)
os.makedirs(LABELED_DIR, exist_ok=True)
os.makedirs(os.path.join(DOCS_IMG_DIR, "clean"), exist_ok=True)
os.makedirs(os.path.join(DOCS_IMG_DIR, "labeled"), exist_ok=True)

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msjhbd.ttc",
    r"C:\Windows\Fonts\msjh.ttc",
    r"C:\Windows\Fonts\kaiu.ttf",
]
FONT_PATH = next((p for p in FONT_CANDIDATES if os.path.exists(p)), None)

META = {
    "A01-exterior": (
        "A01｜全棟建築擬真外觀圖",
        "日式庭園休閒農舍・文化石大門・前院車道與主建築立面",
        [
            (0.18, 0.78, "大門入口與長車道"),
            (0.32, 0.62, "木作休閒涼亭"),
            (0.56, 0.36, "二樓弧形陽台"),
            (0.56, 0.24, "三樓大露台"),
        ],
    ),
    "A02-aerial": (
        "A02｜全區鳥瞰配置圖",
        "深長方正基地・退縮主建築・後方鐵皮增建區（基地尺寸為推估）",
        [
            (0.24, 0.72, "前院車道與大門"),
            (0.34, 0.56, "日式庭園與涼亭"),
            (0.54, 0.44, "主建築（2F+3F露台）"),
            (0.68, 0.30, "鐵皮增建與泡澡池"),
        ],
    ),
    "A03-cutaway": (
        "A03｜擬真 3D 立體剖面配置圖",
        "一樓兩房兩廳三衛・二樓空間（推估）・後方鐵皮增建與下沉式泡澡池",
        [
            (0.45, 0.68, "1F 木作客廳"),
            (0.55, 0.52, "1F 餐廳與廚房"),
            (0.42, 0.36, "2F 起居室與臥室（推估）"),
            (0.75, 0.46, "下沉式泡澡池"),
        ],
    ),
    "A04-floor01": (
        "A04｜一樓俯視平面配置圖",
        "依實景動線建構：木作客廳・兩間臥室・三間衛浴・餐廳廚房・鐵皮增建與泡澡池",
        [
            (0.75, 0.25, "木作客廳"),
            (0.75, 0.72, "臥室（一）＋衛浴"),
            (0.56, 0.72, "臥室（二）"),
            (0.62, 0.42, "中央梯廳"),
            (0.55, 0.20, "餐廳與廚房"),
            (0.32, 0.50, "鐵皮增建大空間"),
            (0.18, 0.20, "下沉式泡澡池"),
        ],
    ),
    "A05-floor02": (
        "A05｜二樓俯視平面配置圖",
        "起居室與弧形陽台為實景確認；其餘四房兩衛隔間為合理推估配置",
        [
            (0.58, 0.85, "弧形寶瓶欄杆陽台"),
            (0.58, 0.66, "二樓起居室"),
            (0.38, 0.66, "臥室（木地板）"),
            (0.49, 0.48, "中央梯廳"),
            (0.38, 0.32, "臥室區（推估）"),
            (0.60, 0.32, "臥室區（推估）"),
        ],
    ),
    "A06-terrace": (
        "A06｜三樓露台配置圖",
        "大面寬露天露台・梯間屋突與不鏽鋼水塔（露台細節為推估）",
        [
            (0.45, 0.50, "三樓大面寬露天露台"),
            (0.60, 0.68, "前側弧形女兒牆"),
            (0.58, 0.32, "梯間屋突與水塔（推估）"),
        ],
    ),
    "A07-exploded": (
        "A07｜樓層分解爆炸圖",
        "一樓・二樓・三樓露台・屋突與鐵皮增建屋頂分層結構示意",
        [
            (0.52, 0.76, "1F 基地與一樓空間"),
            (0.52, 0.52, "2F 二樓空間"),
            (0.52, 0.34, "3F 露天露台"),
            (0.52, 0.18, "屋突與水塔"),
        ],
    ),
    "A08-night": (
        "A08｜日式庭園夜間情境圖",
        "三頭庭園高燈・草坪矮燈與室內暖光照明情境模擬",
        [
            (0.34, 0.62, "涼亭與庭園暖光"),
            (0.56, 0.40, "主建築夜間透光立面"),
        ],
    ),
}

DISCLAIMER = "本圖為 AI 輔助 3D 空間模擬展示，非實際丈量或施工圖；未經複丈確認之尺寸與格局皆屬推估，以現場勘查為準。"


def get_font(size):
    if FONT_PATH:
        return ImageFont.truetype(FONT_PATH, size)
    return ImageFont.load_default()


def add_labels():
    f_title = get_font(68)
    f_sub = get_font(34)
    f_tag = get_font(32)
    f_disc = get_font(24)

    for stem, (title, subtitle, callouts) in META.items():
        clean_png = os.path.join(CLEAN_DIR, f"{stem}.png")
        clean_jpg = os.path.join(CLEAN_DIR, f"{stem}.jpg")
        if not os.path.exists(clean_png):
            print(f"Skip missing {clean_png}")
            continue

        img = Image.open(clean_png).convert("RGBA")
        w, h = img.size
        overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        # Top header bar
        draw.rectangle([0, 0, w, 175], fill=(28, 27, 24, 195))
        draw.text((64, 28), title, font=f_title, fill=(248, 244, 236, 255))
        draw.text((66, 112), subtitle, font=f_sub, fill=(214, 200, 178, 255))

        # Callout pills
        for rx, ry, label in callouts:
            cx, cy = int(rx * w), int(ry * h)
            bbox = draw.textbbox((0, 0), label, font=f_tag)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            pad_x, pad_y = 22, 12
            box = [cx - tw // 2 - pad_x, cy - th // 2 - pad_y, cx + tw // 2 + pad_x, cy + th // 2 + pad_y]
            draw.rounded_rectangle(box, radius=14, fill=(32, 30, 26, 205), outline=(228, 210, 180, 235), width=3)
            draw.text((cx - tw // 2, cy - th // 2 - 4), label, font=f_tag, fill=(255, 252, 245, 255))

        # Bottom disclaimer bar
        draw.rectangle([0, h - 68, w, h], fill=(28, 27, 24, 200))
        draw.text((64, h - 48), DISCLAIMER, font=f_disc, fill=(225, 220, 210, 255))

        combined = Image.alpha_composite(img, overlay).convert("RGB")
        out_png = os.path.join(LABELED_DIR, f"{stem}.png")
        out_jpg = os.path.join(LABELED_DIR, f"{stem}.jpg")
        combined.save(out_png, "PNG")
        combined.save(out_jpg, "JPEG", quality=88, optimize=True)

        # Web-optimized copies (1920x1080 JPG < 1MB each for fast mobile loading)
        web_clean = os.path.join(DOCS_IMG_DIR, "clean", f"{stem}.jpg")
        web_labeled = os.path.join(DOCS_IMG_DIR, "labeled", f"{stem}.jpg")
        web_root = os.path.join(DOCS_IMG_DIR, f"{stem}.jpg")

        img.convert("RGB").resize((1920, 1080), Image.LANCZOS).save(web_clean, "JPEG", quality=84, optimize=True)
        combined.resize((1920, 1080), Image.LANCZOS).save(web_labeled, "JPEG", quality=84, optimize=True)
        shutil.copyfile(web_labeled, web_root)
        print(f"Labeled & exported web images for {stem}")


if __name__ == "__main__":
    add_labels()
