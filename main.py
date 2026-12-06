"""Sunrise Over Toast Mountain — One Egg, One Legendary Breakfast.

Draws a top-down breakfast scene entirely with PIL primitives:
a sunny-side-up egg (yolk as sunrise) on golden toast, avocado,
spinach, cherry tomatoes, coffee, steam, on a wooden table.
Output: /output/entry.png (1024x1024).
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

W = H = 1024


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_wood_table(draw, img):
    # warm wood base
    draw.rectangle([0, 0, W, H], fill=(146, 102, 62))
    plank_h = 128
    rng = random.Random(42)
    for i in range(H // plank_h + 1):
        y0 = i * plank_h
        tone = rng.randint(-12, 12)
        base = (146 + tone, 102 + tone // 2, 62 + tone // 3)
        draw.rectangle([0, y0, W, y0 + plank_h], fill=base)
        # grain lines
        for _ in range(14):
            gy = y0 + rng.randint(6, plank_h - 6)
            alpha_tone = rng.randint(-22, 18)
            gcol = (base[0] + alpha_tone, base[1] + alpha_tone // 2, base[2] + alpha_tone // 3)
            pts = []
            for x in range(-20, W + 21, 40):
                pts.append((x, gy + math.sin(x / 180.0 + rng.random()) * 3))
            draw.line(pts, fill=gcol, width=2)
        # plank seam
        draw.line([(0, y0), (W, y0)], fill=(96, 62, 34), width=4)
        draw.line([(0, y0 + 3), (W, y0 + 3)], fill=(178, 132, 84), width=1)
    # knots
    for (kx, ky) in [(180, 210), (860, 140), (120, 830), (900, 880), (520, 90)]:
        for r in (16, 11, 6):
            draw.ellipse([kx - r, ky - r // 2, kx + r, ky + r // 2], outline=(105, 68, 36), width=2)


def shadow(img, box, blur=18, alpha=90):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box, fill=(30, 18, 8, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))


def draw_plate(draw):
    cx, cy = 470, 520
    # soft shadow handled separately; plate rings
    draw.ellipse([cx - 330, cy - 330, cx + 330, cy + 330], fill=(238, 234, 224))
    draw.ellipse([cx - 330, cy - 330, cx + 330, cy + 330], outline=(205, 198, 182), width=3)
    draw.ellipse([cx - 272, cy - 272, cx + 272, cy + 272], fill=(248, 245, 238))
    draw.ellipse([cx - 272, cy - 272, cx + 272, cy + 272], outline=(220, 213, 196), width=2)
    # thin decorative rim line
    draw.ellipse([cx - 305, cy - 305, cx + 305, cy + 305], outline=(196, 170, 128), width=2)
    return cx, cy


def toast_points(cx, cy, w=430, h=400):
    # toast silhouette: rounded dome top, straight sides, rounded bottom corners
    pts = []
    top_y = cy - h // 2
    # dome arc (left to right over the top)
    for deg in range(180, -1, -6):
        rad = math.radians(deg)
        x = cx + math.cos(rad) * (w // 2)
        y = top_y + 90 - math.sin(rad) * 90
        pts.append((x, y))
    # right side down to bottom-right corner
    pts.append((cx + w // 2, cy + h // 2 - 30))
    for deg in range(0, 91, 15):
        rad = math.radians(deg)
        pts.append((cx + w // 2 - 30 + math.cos(rad) * 30, cy + h // 2 - 30 + math.sin(rad) * 30))
    # bottom edge, then bottom-left corner
    for deg in range(90, 181, 15):
        rad = math.radians(deg)
        pts.append((cx - w // 2 + 30 + math.cos(rad) * 30, cy + h // 2 - 30 + math.sin(rad) * 30))
    # left side back up
    pts.append((cx - w // 2, cy + h // 2 - 30))
    return pts


def draw_toast(draw, cx, cy):
    # crust (outer)
    outer = toast_points(cx, cy, 440, 410)
    draw.polygon(outer, fill=(166, 102, 44))
    # inner crumb slightly smaller, offset down a touch
    inner = toast_points(cx, cy + 6, 396, 368)
    draw.polygon(inner, fill=(232, 184, 110))
    # toasted gradient speckles
    rng = random.Random(7)
    for _ in range(260):
        x = cx + rng.randint(-180, 180)
        y = cy + rng.randint(-160, 165)
        r = rng.randint(2, 6)
        c = rng.choice([(214, 158, 82), (240, 198, 128), (200, 138, 66)])
        draw.ellipse([x - r, y - r, x + r, y + r], fill=c)
    # golden center glow where egg will sit
    draw.ellipse([cx - 150, cy - 120, cx + 150, cy + 110], fill=(238, 194, 120))


def draw_egg(draw, cx, cy):
    # egg white: irregular blob
    rng = random.Random(11)
    pts = []
    for deg in range(0, 360, 8):
        rad = math.radians(deg)
        wobble = 1 + 0.16 * math.sin(rad * 3 + 0.7) + 0.08 * math.sin(rad * 5)
        rx = 168 * wobble
        ry = 138 * wobble
        pts.append((cx + math.cos(rad) * rx, cy + math.sin(rad) * ry))
    draw.polygon(pts, fill=(255, 253, 246))
    draw.line(pts + [pts[0]], fill=(238, 226, 198), width=3)
    # crispy lacy edge hints
    for deg in range(0, 360, 24):
        rad = math.radians(deg)
        x = cx + math.cos(rad) * 165
        y = cy + math.sin(rad) * 135
        draw.ellipse([x - 9, y - 6, x + 9, y + 6], fill=(244, 214, 150))
    # sun rays around yolk (subtle, sunrise motif)
    yolk_cx, yolk_cy, yolk_r = cx - 8, cy - 18, 74
    for deg in range(0, 360, 30):
        rad = math.radians(deg)
        x1 = yolk_cx + math.cos(rad) * (yolk_r + 10)
        y1 = yolk_cy + math.sin(rad) * (yolk_r + 10)
        x2 = yolk_cx + math.cos(rad) * (yolk_r + 30)
        y2 = yolk_cy + math.sin(rad) * (yolk_r + 30)
        draw.line([(x1, y1), (x2, y2)], fill=(252, 200, 84), width=5)
    # yolk: concentric gradient circles, deep orange rim to bright center
    for r in range(yolk_r, 0, -3):
        t = 1 - r / yolk_r
        col = lerp((240, 122, 18), (255, 196, 44), t)
        draw.ellipse([yolk_cx - r, yolk_cy - r, yolk_cx + r, yolk_cy + r], fill=col)
    # yolk highlight
    draw.ellipse([yolk_cx - 34, yolk_cy - 40, yolk_cx + 6, yolk_cy - 8], fill=(255, 226, 130))
    draw.ellipse([yolk_cx - 24, yolk_cy - 34, yolk_cx - 2, yolk_cy - 16], fill=(255, 244, 190))
    # seasoning specks on the white only, keeping the yolk clean and glossy
    placed = 0
    while placed < 26:
        x = cx + rng.randint(-140, 140)
        y = cy + rng.randint(-105, 105)
        if math.hypot(x - yolk_cx, y - yolk_cy) < yolk_r + 14:
            continue
        draw.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(70, 60, 50))
        placed += 1
    return yolk_cx, yolk_cy


def draw_avocado(draw, cx, cy, angle=0):
    # avocado half: dark skin, light flesh, pit
    draw.ellipse([cx - 62, cy - 84, cx + 62, cy + 84], fill=(46, 96, 40))
    draw.ellipse([cx - 52, cy - 74, cx + 52, cy + 74], fill=(168, 208, 108))
    draw.ellipse([cx - 40, cy - 60, cx + 40, cy + 60], fill=(205, 230, 148))
    draw.ellipse([cx - 24, cy + 6, cx + 24, cy + 54], fill=(128, 84, 44))
    draw.ellipse([cx - 14, cy + 14, cx + 4, cy + 30], fill=(160, 112, 62))


def draw_spinach(draw, cx, cy, rot=0.0, scale=1.0):
    # leaf: pointed ellipse via polygon
    pts = []
    length = 110 * scale
    width = 46 * scale
    for t in [i / 20 for i in range(21)]:
        x = -length / 2 + t * length
        y = -width * math.sin(math.pi * t)
        pts.append((x, y))
    for t in [i / 20 for i in range(20, -1, -1)]:
        x = -length / 2 + t * length
        y = width * math.sin(math.pi * t)
        pts.append((x, y))
    cosr, sinr = math.cos(rot), math.sin(rot)
    world = [(cx + x * cosr - y * sinr, cy + x * sinr + y * cosr) for (x, y) in pts]
    draw.polygon(world, fill=(42, 110, 52))
    # center vein
    x1 = cx - math.cos(rot) * length / 2
    y1 = cy - math.sin(rot) * length / 2
    x2 = cx + math.cos(rot) * length / 2
    y2 = cy + math.sin(rot) * length / 2
    draw.line([(x1, y1), (x2, y2)], fill=(96, 168, 96), width=3)


def draw_tomato(draw, cx, cy, r=30):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(216, 44, 36))
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(176, 30, 26), width=2)
    draw.ellipse([cx - r // 2, cy - r // 2 - 4, cx - 2, cy - 6], fill=(246, 120, 100))
    # green stem star
    for deg in range(0, 360, 72):
        rad = math.radians(deg)
        draw.line([(cx, cy - 4), (cx + math.cos(rad) * 10, cy - 4 + math.sin(rad) * 8)],
                  fill=(52, 128, 56), width=3)


def draw_coffee(draw, cx, cy):
    # saucer
    draw.ellipse([cx - 118, cy - 118, cx + 118, cy + 118], fill=(240, 236, 226))
    draw.ellipse([cx - 118, cy - 118, cx + 118, cy + 118], outline=(206, 198, 182), width=3)
    draw.ellipse([cx - 92, cy - 92, cx + 92, cy + 92], outline=(216, 208, 190), width=2)
    # handle (right side): a visible ring so it reads against the saucer
    draw.ellipse([cx + 56, cy - 48, cx + 138, cy + 48], fill=(250, 248, 242))
    draw.ellipse([cx + 56, cy - 48, cx + 138, cy + 48], outline=(188, 178, 158), width=3)
    draw.ellipse([cx + 76, cy - 28, cx + 120, cy + 28], fill=(240, 236, 226))
    draw.ellipse([cx + 76, cy - 28, cx + 120, cy + 28], outline=(188, 178, 158), width=2)
    # cup
    draw.ellipse([cx - 84, cy - 84, cx + 84, cy + 84], fill=(250, 248, 242))
    draw.ellipse([cx - 84, cy - 84, cx + 84, cy + 84], outline=(200, 192, 174), width=3)
    # coffee surface with crema ring
    draw.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], fill=(92, 52, 26))
    draw.ellipse([cx - 62, cy - 62, cx + 62, cy + 62], fill=(74, 40, 20))
    # latte swirl
    draw.arc([cx - 38, cy - 34, cx + 30, cy + 30], start=200, end=520, fill=(196, 144, 92), width=6)
    draw.arc([cx - 18, cy - 16, cx + 34, cy + 26], start=20, end=300, fill=(210, 162, 108), width=5)
    draw.ellipse([cx - 10, cy - 8, cx + 12, cy + 10], fill=(222, 178, 122))
    # spoon on saucer
    draw.line([(cx - 96, cy + 74), (cx - 40, cy + 30)], fill=(176, 176, 182), width=6)
    draw.ellipse([cx - 46, cy + 18, cx - 26, cy + 36], fill=(196, 196, 202))


def draw_steam(draw, cx, cy, height=120, phase=0.0, color=(255, 255, 255)):
    pts = []
    for i in range(41):
        t = i / 40
        y = cy - t * height
        x = cx + math.sin(t * math.pi * 2.2 + phase) * 16 * (0.4 + t)
        pts.append((x, y))
    draw.line(pts, fill=color, width=5)


def main():
    img = Image.new("RGB", (W, H), (146, 102, 62))
    draw = ImageDraw.Draw(img)
    draw_wood_table(draw, img)

    # plate shadow + plate
    shadow(img, [150, 210, 820, 860], blur=22, alpha=80)
    draw = ImageDraw.Draw(img)
    pcx, pcy = draw_plate(draw)

    # greens bed peeking out from under the toast
    draw_spinach(draw, pcx - 225, pcy + 165, rot=0.5, scale=1.25)
    draw_spinach(draw, pcx + 220, pcy + 155, rot=-0.6, scale=1.25)
    draw_spinach(draw, pcx - 240, pcy - 55, rot=1.2, scale=1.1)
    draw_spinach(draw, pcx + 235, pcy - 85, rot=2.0, scale=1.1)
    draw_spinach(draw, pcx - 40, pcy + 225, rot=0.1, scale=1.15)
    draw_spinach(draw, pcx + 60, pcy - 225, rot=-0.3, scale=1.0)

    # toast + egg (the mountain and its sunrise)
    draw_toast(draw, pcx, pcy - 6)
    draw_egg(draw, pcx, pcy - 14)

    # a couple of leaves tucked over the toast corners for garnish
    draw_spinach(draw, pcx - 185, pcy + 150, rot=0.9, scale=0.85)
    draw_spinach(draw, pcx + 180, pcy - 140, rot=2.4, scale=0.85)

    # avocado halves on plate corners
    draw_avocado(draw, pcx - 215, pcy - 175)
    draw_avocado(draw, pcx + 222, pcy + 185)

    # cherry tomatoes scattered
    for (tx, ty, tr) in [(pcx - 245, pcy + 60, 30), (pcx - 205, pcy + 105, 24),
                         (pcx + 240, pcy - 40, 28), (pcx + 205, pcy - 195, 24),
                         (pcx - 90, pcy + 240, 26), (pcx + 110, pcy + 235, 22)]:
        draw_tomato(draw, tx, ty, tr)

    # coffee cup top-right, with shadow
    shadow(img, [742, 118, 1010, 386], blur=16, alpha=70)
    draw = ImageDraw.Draw(img)
    draw_coffee(draw, 856, 242)

    # small juice glass bottom-left for color balance
    draw.ellipse([96, 756, 236, 896], fill=(238, 234, 224))
    draw.ellipse([108, 768, 224, 884], fill=(250, 156, 32))
    draw.ellipse([122, 782, 210, 870], fill=(254, 178, 52))
    draw.ellipse([136, 792, 168, 820], fill=(255, 206, 110))
    draw.line([(196, 780), (226, 712)], fill=(216, 60, 60), width=9)

    # fork left of plate
    fx = 108
    draw.line([(fx, 330), (fx, 560)], fill=(178, 178, 184), width=10)
    for i in range(4):
        draw.line([(fx - 18 + i * 12, 330), (fx - 18 + i * 12, 282)], fill=(178, 178, 184), width=5)
    draw.line([(fx - 20, 332), (fx + 20, 332)], fill=(178, 178, 184), width=6)

    # steam: over egg and coffee (drawn last, soft white)
    steam_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(steam_layer)
    draw_steam(sd, pcx - 60, pcy - 150, height=110, phase=0.3, color=(255, 255, 255, 170))
    draw_steam(sd, pcx + 40, pcy - 160, height=130, phase=2.1, color=(255, 255, 255, 150))
    draw_steam(sd, 830, 180, height=105, phase=1.0, color=(255, 255, 255, 170))
    draw_steam(sd, 882, 186, height=90, phase=3.0, color=(255, 255, 255, 140))
    steam_layer = steam_layer.filter(ImageFilter.GaussianBlur(2))
    img = Image.alpha_composite(img.convert("RGBA"), steam_layer).convert("RGB")

    # gentle vignette to focus the plate
    vignette = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vignette)
    vd.ellipse([-220, -220, W + 220, H + 220], fill=255)
    vignette = vignette.filter(ImageFilter.GaussianBlur(120))
    dark = Image.new("RGB", (W, H), (40, 24, 10))
    img = Image.composite(img, dark, vignette)

    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        out = os.path.join("output", "entry.png")
        os.makedirs("output", exist_ok=True)
    img.save(out, "PNG", optimize=True)
    # also keep a local copy next to the script for inspection when /output was used
    try:
        os.makedirs("output", exist_ok=True)
        img.save(os.path.join("output", "entry.png"), "PNG", optimize=True)
    except OSError:
        pass
    print(f"wrote {out} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
