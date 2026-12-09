"""
Generate original, seamless, commercially safe PBR textures for the farmhouse project.
All textures are procedurally generated with NumPy + Pillow (CC0 / original project assets).
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "docs", "assets", "textures")
)
os.makedirs(OUT_DIR, exist_ok=True)
RNG = np.random.default_rng(42)


def save_img(arr: np.ndarray, name: str, quality: int = 88) -> None:
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr)
    path = os.path.join(OUT_DIR, name)
    img.save(path, "JPEG", quality=quality, optimize=True)
    print(f"Generated {name} ({img.size[0]}x{img.size[1]})")


def gen_driveway_paver(size: int = 512) -> None:
    """Gray interlocking concrete pavers matching front driveway photos."""
    arr = np.zeros((size, size, 3), dtype=np.float32)
    rows, cols = 8, 4
    rh, cw = size // rows, size // cols
    for r in range(rows):
        offset = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            base = 132 + RNG.uniform(-10, 10)
            y0, y1 = r * rh, (r + 1) * rh
            x0, x1 = c * cw + offset, (c + 1) * cw + offset
            xs = max(0, x0)
            xe = min(size, x1)
            if xs >= xe:
                continue
            arr[y0:y1, xs:xe, :] = [base, base + 1, base - 2]
            # subtle surface grain
            noise = RNG.normal(0, 4.5, (y1 - y0, xe - xs, 1))
            arr[y0:y1, xs:xe, :] += noise
            # mortar joints
            arr[y0:min(y0 + 2, size), xs:xe, :] = 82
            if 0 <= x0 < size:
                arr[y0:y1, x0:min(x0 + 2, size), :] = 82
    save_img(arr, "driveway_paver.jpg")


def gen_facade_white_tile(size: int = 512) -> None:
    """Warm off-white square exterior wall tiles with dark grout lines."""
    arr = np.full((size, size, 3), [232, 226, 214], dtype=np.float32)
    n = 16
    step = size // n
    for r in range(n):
        for c in range(n):
            shade = RNG.uniform(-5, 5)
            y0, y1 = r * step, (r + 1) * step
            x0, x1 = c * step, (c + 1) * step
            arr[y0:y1, x0:x1, :] += shade
            arr[y0:y0 + 2, x0:x1, :] = [135, 130, 122]
            arr[y0:y1, x0:x0 + 2, :] = [135, 130, 122]
    arr += RNG.normal(0, 2.0, (size, size, 1))
    save_img(arr, "facade_white_tile.jpg")


def gen_white_wall_tile(size: int = 512) -> None:
    """Indoor half-wall glossy white rectangular tiles."""
    arr = np.full((size, size, 3), [242, 241, 236], dtype=np.float32)
    rows, cols = 8, 8
    rh, cw = size // rows, size // cols
    for r in range(rows):
        for c in range(cols):
            y0, x0 = r * rh, c * cw
            arr[y0:y0 + 2, x0:x0 + cw, :] = [195, 194, 190]
            arr[y0:y0 + rh, x0:x0 + 2, :] = [195, 194, 190]
    arr += RNG.normal(0, 1.5, (size, size, 1))
    save_img(arr, "white_wall_tile.jpg")


def gen_stone_wall(size: int = 512) -> None:
    """Dark irregular stone masonry perimeter wall."""
    img = Image.new("RGB", (size, size), (95, 92, 86))
    draw = ImageDraw.Draw(img)
    grid = 6
    cell = size // grid
    for r in range(grid):
        for c in range(grid):
            cx = int((c + 0.5 + RNG.uniform(-0.15, 0.15)) * cell)
            cy = int((r + 0.5 + RNG.uniform(-0.15, 0.15)) * cell)
            rx = int(cell * RNG.uniform(0.36, 0.48))
            ry = int(cell * RNG.uniform(0.34, 0.46))
            tone = int(RNG.integers(68, 128))
            col = (tone + int(RNG.integers(-6, 8)), tone + int(RNG.integers(-6, 6)), tone - 4)
            pts = []
            for k in range(7):
                ang = 2 * np.pi * k / 7 + RNG.uniform(-0.2, 0.2)
                rr = RNG.uniform(0.78, 1.05)
                pts.append((cx + int(rx * rr * np.cos(ang)), cy + int(ry * rr * np.sin(ang))))
            draw.polygon(pts, fill=col, outline=(145, 140, 130))
    arr = np.array(img, dtype=np.float32)
    arr += RNG.normal(0, 6.0, (size, size, 1))
    save_img(arr, "stone_wall.jpg")


def gen_gate_pillar_stone(size: int = 512) -> None:
    """Warm beige stacked culture stone for gate pillars."""
    arr = np.full((size, size, 3), [195, 180, 152], dtype=np.float32)
    rows = 10
    rh = size // rows
    for r in range(rows):
        y0, y1 = r * rh, (r + 1) * rh
        offset = (r % 2) * 45
        x = -offset
        while x < size:
            w = int(RNG.integers(75, 135))
            xs, xe = max(0, x), min(size, x + w)
            if xs < xe:
                tone = RNG.uniform(-16, 16)
                arr[y0:y1, xs:xe, 0] += tone
                arr[y0:y1, xs:xe, 1] += tone * 0.9
                arr[y0:y1, xs:xe, 2] += tone * 0.7
                arr[y0:min(y0 + 3, size), xs:xe, :] = [142, 130, 112]
                if 0 <= x < size:
                    arr[y0:y1, x:min(x + 3, size), :] = [142, 130, 112]
            x += w
    arr += RNG.normal(0, 5.0, (size, size, 1))
    save_img(arr, "gate_pillar_stone.jpg")


def gen_terrazzo_floor(size: int = 512) -> None:
    """Taiwan classic gray-white terrazzo floor."""
    arr = np.full((size, size, 3), [192, 190, 184], dtype=np.float32)
    arr += RNG.normal(0, 5.0, (size, size, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(img)
    colors = [(95, 95, 92), (125, 122, 115), (225, 222, 215), (155, 145, 130), (70, 72, 74)]
    for _ in range(1800):
        x = int(RNG.integers(0, size))
        y = int(RNG.integers(0, size))
        r = int(RNG.integers(1, 5))
        c = colors[int(RNG.integers(0, len(colors)))]
        draw.ellipse((x - r, y - r, x + r, y + r), fill=c)
    img = img.filter(ImageFilter.GaussianBlur(radius=0.35))
    save_img(np.array(img), "terrazzo_floor.jpg")


def gen_wood_plank(size: int = 512) -> None:
    """Warm honey/teak wood planks for living room and bedrooms."""
    arr = np.zeros((size, size, 3), dtype=np.float32)
    planks = 8
    pw = size // planks
    y_coord = np.linspace(0, 12, size)[:, None]
    for p in range(planks):
        y0, y1 = p * pw, (p + 1) * pw
        base = np.array([174, 108, 56], dtype=np.float32) + RNG.uniform(-14, 14, 3)
        grain = np.sin(np.linspace(0, 35, pw)[:, None] + RNG.uniform(0, 6)) * 8.0
        arr[y0:y1, :, :] = base + grain[:, :, None] * 0.6
        arr[y0:y0 + 2, :, :] = [88, 52, 26]
    # Vertical plank joints
    for p in range(planks):
        y0, y1 = p * pw, (p + 1) * pw
        jx = int((p * 173 + 90) % size)
        arr[y0:y1, jx:min(jx + 2, size), :] = [88, 52, 26]
    arr += RNG.normal(0, 3.5, (size, size, 1))
    save_img(arr, "wood_plank.jpg")


def gen_grass_lawn(size: int = 512) -> None:
    """Lush Japanese garden lawn texture."""
    base = np.full((size, size, 3), [76, 124, 46], dtype=np.float32)
    n1 = RNG.normal(0, 12, (size // 4, size // 4, 3))
    n1_img = Image.fromarray(np.clip(128 + n1, 0, 255).astype(np.uint8)).resize((size, size), Image.BILINEAR)
    n1_arr = (np.array(n1_img, dtype=np.float32) - 128.0) * 0.9
    fine = RNG.normal(0, 9, (size, size, 1))
    arr = base + n1_arr + fine
    arr[:, :, 1] += 8
    save_img(arr, "grass_lawn.jpg")


def gen_corrugated_metal(size: int = 512) -> None:
    """Corrugated metal sheet for annex walls/roof and rolling door."""
    x = np.linspace(0, 24 * np.pi, size)
    wave = (np.sin(x) * 22.0)[None, :, None]
    arr = np.full((size, size, 3), [172, 178, 184], dtype=np.float32) + wave
    arr += RNG.normal(0, 2.5, (size, size, 1))
    save_img(arr, "corrugated_metal.jpg")


def gen_pool_tile(size: int = 512) -> None:
    """White and gray-blue mosaic tiles for sunken bath pool."""
    arr = np.full((size, size, 3), [228, 232, 234], dtype=np.float32)
    n = 16
    step = size // n
    for r in range(n):
        for c in range(n):
            y0, y1 = r * step, (r + 1) * step
            x0, x1 = c * step, (c + 1) * step
            if RNG.random() < 0.28:
                arr[y0:y1, x0:x1, :] = [138, 154, 164]
            elif RNG.random() < 0.15:
                arr[y0:y1, x0:x1, :] = [184, 194, 200]
            arr[y0:y0 + 2, x0:x1, :] = [110, 118, 122]
            arr[y0:y1, x0:x0 + 2, :] = [110, 118, 122]
    save_img(arr, "pool_tile.jpg")


if __name__ == "__main__":
    gen_driveway_paver()
    gen_facade_white_tile()
    gen_white_wall_tile()
    gen_stone_wall()
    gen_gate_pillar_stone()
    gen_terrazzo_floor()
    gen_wood_plank()
    gen_grass_lawn()
    gen_corrugated_metal()
    gen_pool_tile()
    print("All procedural PBR textures generated successfully.")
