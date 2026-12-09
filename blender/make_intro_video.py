"""
Generate a 1080p 30fps MP4 showcase introduction video for the
AI Real Estate 3D Interactive Showcase (Farmhouse 001) using Pillow + FFmpeg.
"""
import os
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJ_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
IMG_DIR = os.path.join(PROJ_DIR, "docs", "properties", "farmhouse-001", "images")
OUT_MP4 = os.path.join(PROJ_DIR, "intro_farmhouse_3d_showcase.mp4")

W, H = 1920, 1080
FPS = 30

FONT_BOLD = r"C:\Windows\Fonts\msjhbd.ttc"
FONT_REG = r"C:\Windows\Fonts\msjh.ttc"
if not os.path.exists(FONT_BOLD):
    FONT_BOLD = FONT_REG


def get_font(size, bold=True):
    p = FONT_BOLD if bold else FONT_REG
    return ImageFont.truetype(p, size) if os.path.exists(p) else ImageFont.load_default()


F_HERO = get_font(62, True)
F_TITLE = get_font(44, True)
F_SUB = get_font(28, False)
F_DISC = get_font(22, False)

SCENES = [
    {
        "img": os.path.join(IMG_DIR, "clean", "A01-exterior.jpg"),
        "dur": 4.5,
        "z0": 1.00, "z1": 1.08,
        "title": "AI 房仲 3D 互動賞屋展示系統",
        "sub": "日式庭園休閒農舍｜Blender + Three.js 雙成品視覺化模板",
        "hero": True,
    },
    {
        "img": os.path.join(IMG_DIR, "clean", "A02-aerial.jpg"),
        "dur": 4.5,
        "z0": 1.07, "z1": 1.00,
        "title": "全區鳥瞰與基地配置（部分尺寸為推估）",
        "sub": "深長方正基地・前院寬闊車道・木作涼亭與退縮主建築",
    },
    {
        "img": os.path.join(IMG_DIR, "clean", "A03-cutaway.jpg"),
        "dur": 4.5,
        "z0": 1.00, "z1": 1.07,
        "title": "3D 立體剖面與單一模型同步架構",
        "sub": "同一份 Blender 建築模型同步產出 4K 配置圖與 1.43 MB 網頁 GLB",
    },
    {
        "img": os.path.join(IMG_DIR, "labeled", "A04-floor01.jpg"),
        "dur": 5.0,
        "z0": 1.00, "z1": 1.05,
        "title": "一樓實景動線完整還原",
        "sub": "原木客廳・雙臥室・三衛浴・餐廳廚房・後方鐵皮增建與下沉式泡澡池",
    },
    {
        "img": os.path.join(IMG_DIR, "rooms", "room-living-1f.jpg"),
        "dur": 3.0,
        "z0": 1.00, "z1": 1.08,
        "title": "空間特寫｜一樓全木作客廳",
        "sub": "原木企口板牆面與暖木地板質感模擬",
    },
    {
        "img": os.path.join(IMG_DIR, "rooms", "room-pool.jpg"),
        "dur": 3.5,
        "z0": 1.06, "z1": 1.00,
        "title": "空間特寫｜鐵皮增建下沉式泡澡池",
        "sub": "電動鐵捲門旁矮牆圍塑之階梯式下沉泡澡空間",
    },
    {
        "img": os.path.join(IMG_DIR, "labeled", "A05-floor02.jpg"),
        "dur": 4.0,
        "z0": 1.00, "z1": 1.05,
        "title": "二樓起居室、弧形陽台與三樓露台",
        "sub": "起居室與弧形寶瓶欄杆陽台為實景確認；其餘隔間標記為合理推估",
    },
    {
        "img": os.path.join(IMG_DIR, "clean", "A07-exploded.jpg"),
        "dur": 4.5,
        "z0": 1.00, "z1": 1.06,
        "title": "網頁支援即時樓層切換與分解動畫",
        "sub": "全棟／一樓／二樓／三樓／庭院／鐵皮增建一鍵平滑切換",
    },
    {
        "img": os.path.join(IMG_DIR, "clean", "A08-night.jpg"),
        "dur": 4.5,
        "z0": 1.06, "z1": 1.00,
        "title": "白天・黃昏・夜晚三種光影即時切換",
        "sub": "360° 互動旋轉｜10 站自動導覽｜手機響應式｜QR Code 分享",
    },
    {
        "img": os.path.join(IMG_DIR, "clean", "A06-terrace.jpg"),
        "dur": 4.5,
        "z0": 1.00, "z1": 1.04,
        "title": "可重複使用的房仲 3D 展示模板",
        "sub": "替換 GLB、配置圖與 property.json 即可快速上線新物件",
        "outro": True,
    },
]

DISCLAIMER = "本系統為AI輔助3D空間模擬展示模板，非實際丈量、建築施工圖或正式不動產廣告。建物格局、尺寸、建材、設備及使用現況，以現場勘查及正式文件為準。"


def make_overlay(scene):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)

    if scene.get("hero"):
        # Center-bottom hero banner
        draw.rounded_rectangle([140, 740, W - 140, 965], radius=24, fill=(32, 28, 24, 210), outline=(228, 206, 174, 220), width=3)
        draw.text((195, 775), scene["title"], font=F_HERO, fill=(252, 248, 240, 255))
        draw.text((198, 868), scene["sub"], font=F_SUB, fill=(224, 204, 175, 255))
    else:
        # Lower third card
        draw.rectangle([0, H - 200, W, H], fill=(28, 25, 22, 210))
        draw.rectangle([0, H - 200, 14, H], fill=(178, 134, 88, 255))
        draw.text((54, H - 178), scene["title"], font=F_TITLE, fill=(252, 248, 240, 255))
        draw.text((56, H - 114), scene["sub"], font=F_SUB, fill=(222, 206, 184, 255))
        draw.text((56, H - 52), DISCLAIMER, font=F_DISC, fill=(185, 178, 168, 255))

    if scene.get("outro"):
        draw.rounded_rectangle([320, 280, W - 320, 520], radius=22, fill=(32, 28, 24, 220), outline=(228, 206, 174, 220), width=3)
        draw.text((380, 325), "歡迎使用本機預覽或部署至 GitHub Pages", font=F_TITLE, fill=(252, 248, 240, 255))
        draw.text((380, 405), "全系統採純靜態模組架構，支援電腦、平板與手機瀏覽器即時互動", font=F_SUB, fill=(224, 204, 175, 255))

    return ov


def ken_burns_frame(base_img, overlay_rgba, zoom):
    # Resize crop around center
    cw = int(round(W / zoom))
    ch = int(round(H / zoom))
    x0 = (W - cw) // 2
    y0 = (H - ch) // 2
    cropped = base_img.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR)
    comp = Image.alpha_composite(cropped.convert("RGBA"), overlay_rgba).convert("RGB")
    return np.array(comp, dtype=np.uint8)


def main():
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{W}x{H}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "19",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        OUT_MP4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    fade_frames = 10
    prev_last = None

    for idx, sc in enumerate(SCENES):
        base = Image.open(sc["img"]).convert("RGB").resize((W, H), Image.LANCZOS)
        ov = make_overlay(sc)
        n_frames = int(round(sc["dur"] * FPS))
        print(f"Encoding scene {idx+1}/{len(SCENES)}: {sc['title']} ({n_frames} frames)")

        for f in range(n_frames):
            t = f / max(1, n_frames - 1)
            zoom = sc["z0"] + (sc["z1"] - sc["z0"]) * t
            arr = ken_burns_frame(base, ov, zoom)

            # Crossfade with previous scene
            if prev_last is not None and f < fade_frames:
                alpha = (f + 1) / (fade_frames + 1)
                arr = ((1.0 - alpha) * prev_last + alpha * arr).astype(np.uint8)
            elif idx == 0 and f < fade_frames:
                alpha = (f + 1) / (fade_frames + 1)
                arr = (alpha * arr).astype(np.uint8)

            # Fade out at very end
            if idx == len(SCENES) - 1 and f >= n_frames - fade_frames:
                alpha = (n_frames - f) / (fade_frames + 1)
                arr = (alpha * arr).astype(np.uint8)

            proc.stdin.write(arr.tobytes())
            if f == n_frames - 1:
                prev_last = arr.astype(np.float32)

    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="ignore")
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed ({ret}):\n{err}")

    size_mb = os.path.getsize(OUT_MP4) / (1024 * 1024)
    print(f"Successfully created {OUT_MP4} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
