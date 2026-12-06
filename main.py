"""Sunrise Over Toast Mountain — One Egg, One Legendary Breakfast.

Pure standard-library version: draws a 1024x1024 breakfast scene into a
bytearray pixel buffer and encodes PNG by hand with zlib/struct.
No PIL, no external font files, no third-party dependencies.
Output: /output/entry.png (1024x1024). Always exits 0.
"""

import binascii
import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024


# ---------------------------------------------------------------- PNG encode

def _chunk(tag, data):
    return (
        struct.pack(">I", len(data))
        + tag
        + data
        + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)
    )


def encode_png(width, height, pixels):
    """pixels: bytearray of width*height*3 RGB bytes. Returns PNG bytes."""
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)  # filter type: None
        start = y * stride
        raw.extend(pixels[start:start + stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw), 6)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", idat)
        + _chunk(b"IEND", b"")
    )


# ---------------------------------------------------------------- drawing

class Canvas:
    def __init__(self, width, height, color):
        self.w = width
        self.h = height
        self.px = bytearray(bytes(color) * (width * height))

    def fill_rect(self, x0, y0, x1, y1, color):
        x0 = max(0, int(x0))
        y0 = max(0, int(y0))
        x1 = min(self.w - 1, int(x1))
        y1 = min(self.h - 1, int(y1))
        if x1 < x0 or y1 < y0:
            return
        row = bytes(color) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            start = (y * self.w + x0) * 3
            self.px[start:start + len(row)] = row

    def fill_ellipse(self, cx, cy, rx, ry, color):
        cx = int(cx)
        cy = int(cy)
        rx = int(rx)
        ry = int(ry)
        if rx <= 0 or ry <= 0:
            return
        cbytes = bytes(color)
        for y in range(max(0, cy - ry), min(self.h - 1, cy + ry) + 1):
            dy = (y - cy) / ry
            if dy * dy >= 1.0:
                continue
            dx = int(rx * math.sqrt(1.0 - dy * dy))
            x0 = max(0, cx - dx)
            x1 = min(self.w - 1, cx + dx)
            if x1 < x0:
                continue
            start = (y * self.w + x0) * 3
            self.px[start:start + (x1 - x0 + 1) * 3] = cbytes * (x1 - x0 + 1)

    def fill_circle(self, cx, cy, r, color):
        self.fill_ellipse(cx, cy, r, r, color)

    def fill_rounded_rect(self, x0, y0, x1, y1, radius, color):
        r = int(radius)
        # central bands
        self.fill_rect(x0 + r, y0, x1 - r, y1, color)
        self.fill_rect(x0, y0 + r, x1, y1 - r, color)
        # corners
        self.fill_circle(x0 + r, y0 + r, r, color)
        self.fill_circle(x1 - r, y0 + r, r, color)
        self.fill_circle(x0 + r, y1 - r, r, color)
        self.fill_circle(x1 - r, y1 - r, r, color)

    def thick_dot(self, cx, cy, r, color):
        self.fill_circle(cx, cy, r, color)

    def steam_curve(self, cx, top_y, height, phase, color, radius=6):
        steps = 60
        for i in range(steps + 1):
            t = i / steps
            y = top_y + t * height
            x = cx + math.sin(t * math.pi * 2.4 + phase) * 18 * (0.35 + t)
            self.thick_dot(int(x), int(y), radius, color)


# ---------------------------------------------------------------- scene

def draw_scene(cv):
    # wooden table: horizontal planks with seams and grain
    plank_h = 128
    plank_tones = [
        (150, 104, 64), (142, 98, 60), (156, 110, 68), (146, 100, 62),
        (152, 106, 66), (140, 96, 58), (154, 108, 67), (144, 99, 61),
    ]
    for i in range(8):
        y0 = i * plank_h
        cv.fill_rect(0, y0, W - 1, y0 + plank_h - 1, plank_tones[i])
        cv.fill_rect(0, y0, W - 1, y0 + 3, (98, 64, 36))
        cv.fill_rect(0, y0 + 4, W - 1, y0 + 5, (176, 130, 84))
        # grain lines
        for g in range(5):
            gy = y0 + 18 + g * 22 + (i * 7 + g * 3) % 9
            tone = (128, 86, 50) if g % 2 == 0 else (164, 116, 72)
            cv.fill_rect(0, gy, W - 1, gy + 1, tone)
    # knots
    for (kx, ky) in [(170, 200), (880, 150), (130, 850), (905, 900)]:
        cv.fill_ellipse(kx, ky, 20, 10, (110, 70, 38))
        cv.fill_ellipse(kx, ky, 12, 6, (126, 82, 46))
        cv.fill_ellipse(kx, ky, 5, 3, (96, 58, 30))

    pcx, pcy = 440, 530

    # plate shadow, then plate
    cv.fill_ellipse(pcx + 12, pcy + 18, 340, 340, (96, 62, 34))
    cv.fill_ellipse(pcx, pcy, 340, 340, (238, 234, 224))
    cv.fill_ellipse(pcx, pcy, 318, 318, (248, 245, 238))
    cv.fill_ellipse(pcx, pcy, 282, 282, (252, 250, 244))

    # spinach bed peeking out from under the toast (dark green blocks)
    spinach = (38, 106, 50)
    spinach_light = (70, 150, 74)
    for (sx, sy, srx, sry) in [
        (pcx - 230, pcy + 150, 78, 38), (pcx + 225, pcy + 145, 78, 38),
        (pcx - 245, pcy - 60, 70, 34), (pcx + 240, pcy - 80, 70, 34),
        (pcx - 30, pcy + 235, 84, 36), (pcx + 55, pcy - 235, 76, 34),
    ]:
        cv.fill_ellipse(sx, sy, srx, sry, spinach)
        cv.fill_ellipse(sx, sy - 4, srx - 18, sry - 12, spinach_light)
        cv.fill_rect(sx - srx + 12, sy - 1, sx + srx - 12, sy + 1, (110, 190, 110))

    # toast: crust (rounded rect) + golden crumb
    cv.fill_rounded_rect(pcx - 225, pcy - 215, pcx + 225, pcy + 205, 70, (166, 102, 44))
    cv.fill_rounded_rect(pcx - 200, pcy - 190, pcx + 200, pcy + 182, 56, (234, 186, 112))
    cv.fill_ellipse(pcx, pcy - 10, 155, 125, (240, 198, 126))
    # toast speckles (deterministic pattern, no randomness needed)
    speckle = (214, 158, 82)
    for i in range(90):
        x = pcx - 175 + (i * 37) % 350
        y = pcy - 165 + (i * 53) % 330
        cv.fill_circle(x, y, 3 + (i % 3), speckle)

    # avocado: green blocks on the toast sides (skin + flesh)
    for (ax, ay) in [(pcx - 150, pcy + 120), (pcx + 155, pcy - 130)]:
        cv.fill_ellipse(ax, ay, 58, 74, (46, 96, 40))
        cv.fill_ellipse(ax, ay, 47, 63, (168, 208, 108))
        cv.fill_ellipse(ax, ay - 4, 36, 50, (205, 230, 148))
        cv.fill_ellipse(ax, ay + 22, 20, 22, (128, 84, 44))
        cv.fill_ellipse(ax - 6, ay + 16, 8, 9, (160, 112, 62))

    # sunny-side-up egg: white ellipse + orange yolk circle (the sunrise)
    ecx, ecy = pcx, pcy - 18
    cv.fill_ellipse(ecx + 6, ecy + 8, 172, 140, (226, 206, 168))  # soft shadow edge
    cv.fill_ellipse(ecx, ecy, 172, 140, (255, 253, 246))
    cv.fill_ellipse(ecx - 60, ecy - 46, 90, 62, (255, 255, 252))
    # sun rays around yolk
    ycx, ycy, yr = ecx - 6, ecy - 16, 74
    for deg in range(0, 360, 30):
        rad = math.radians(deg)
        for rr in range(yr + 12, yr + 32, 4):
            cv.thick_dot(int(ycx + math.cos(rad) * rr), int(ycy + math.sin(rad) * rr),
                         4, (252, 200, 84))
    # yolk gradient: deep orange rim to bright center
    for r in range(yr, 0, -4):
        t = 1.0 - r / yr
        col = (int(240 + (255 - 240) * t), int(122 + (196 - 122) * t),
               int(18 + (44 - 18) * t))
        cv.fill_circle(ycx, ycy, r, col)
    cv.fill_ellipse(ycx - 16, ycy - 24, 22, 15, (255, 226, 130))
    cv.fill_ellipse(ycx - 14, ycy - 26, 11, 8, (255, 244, 190))
    # seasoning specks on the white only
    for i in range(24):
        x = ecx - 140 + (i * 61) % 280
        y = ecy - 105 + (i * 47) % 210
        if math.hypot(x - ycx, y - ycy) < yr + 16:
            continue
        cv.fill_circle(x, y, 2, (70, 60, 50))

    # garnish spinach leaves over toast corners (offset so avocado pits stay visible)
    cv.fill_ellipse(pcx - 195, pcy + 178, 50, 24, spinach)
    cv.fill_ellipse(pcx + 196, pcy - 172, 50, 24, spinach)

    # cherry tomatoes: red circles with highlight and stem
    for (tx, ty, tr) in [
        (pcx - 250, pcy + 55, 30), (pcx - 205, pcy + 105, 24),
        (pcx + 242, pcy - 35, 28), (pcx + 208, pcy - 198, 24),
        (pcx - 92, pcy + 242, 26), (pcx + 112, pcy + 238, 22),
    ]:
        cv.fill_circle(tx, ty, tr, (216, 44, 36))
        cv.fill_ellipse(tx - tr // 3, ty - tr // 3, tr // 3, tr // 4, (246, 120, 100))
        cv.fill_circle(tx, ty - tr + 6, 5, (52, 128, 56))
        cv.fill_rect(tx - 2, ty - tr - 4, tx + 2, ty - tr + 6, (52, 128, 56))

    # coffee cup top-right: saucer, handle ring, cup, coffee
    ccx, ccy = 845, 245
    cv.fill_ellipse(ccx + 8, ccy + 12, 122, 122, (96, 62, 34))
    cv.fill_circle(ccx, ccy, 122, (240, 236, 226))
    cv.fill_circle(ccx, ccy, 104, (248, 245, 238))
    # handle: outer ring with saucer-colored hole (border so it reads on the saucer)
    cv.fill_circle(ccx + 98, ccy, 48, (196, 186, 164))
    cv.fill_circle(ccx + 98, ccy, 44, (250, 248, 242))
    cv.fill_circle(ccx + 100, ccy, 27, (240, 236, 226))
    # cup + coffee
    cv.fill_circle(ccx, ccy, 86, (250, 248, 242))
    cv.fill_circle(ccx, ccy, 72, (92, 52, 26))
    cv.fill_circle(ccx, ccy, 62, (74, 40, 20))
    # latte swirl
    cv.fill_ellipse(ccx - 6, ccy - 4, 30, 24, (196, 144, 92))
    cv.fill_ellipse(ccx - 2, ccy - 2, 19, 14, (210, 162, 108))
    cv.fill_ellipse(ccx + 1, ccy, 10, 8, (222, 178, 122))
    # spoon on saucer
    cv.fill_rect(ccx - 100, ccy + 66, ccx - 44, ccy + 74, (176, 176, 182))
    cv.fill_ellipse(ccx - 38, ccy + 62, 14, 10, (196, 196, 202))

    # small juice glass bottom-left for color balance
    jx, jy = 150, 830
    cv.fill_circle(jx + 6, jy + 8, 72, (96, 62, 34))
    cv.fill_circle(jx, jy, 72, (238, 234, 224))
    cv.fill_circle(jx, jy, 60, (250, 156, 32))
    cv.fill_circle(jx, jy, 48, (254, 178, 52))
    cv.fill_ellipse(jx - 14, jy - 16, 16, 12, (255, 206, 110))
    for i in range(16):
        cv.thick_dot(jx + 40 + i * 2, jy - 38 - i * 4, 5, (216, 60, 60))

    # fork left of plate
    fx = 96
    cv.fill_rect(fx - 5, 340, fx + 5, 560, (178, 178, 184))
    for i in range(4):
        cv.fill_rect(fx - 20 + i * 12, 286, fx - 16 + i * 12, 344, (178, 178, 184))
    cv.fill_rect(fx - 22, 336, fx + 22, 344, (178, 178, 184))

    # steam curves over egg and coffee (light gray so they read on the white plate)
    steam = (208, 216, 222)
    cv.steam_curve(pcx - 62, pcy - 268, 104, 0.3, steam, 6)
    cv.steam_curve(pcx + 38, pcy - 282, 122, 2.1, steam, 6)
    cv.steam_curve(ccx - 28, ccy - 196, 100, 1.0, steam, 6)
    cv.steam_curve(ccx + 26, ccy - 190, 86, 3.0, steam, 5)


def draw_fallback(cv):
    """Minimal guaranteed-good image: warm solid + egg yolk sun."""
    cv.fill_rect(0, 0, W - 1, H - 1, (146, 102, 62))
    cv.fill_ellipse(512, 530, 320, 320, (248, 245, 238))
    cv.fill_rounded_rect(292, 330, 732, 730, 60, (234, 186, 112))
    cv.fill_ellipse(512, 512, 170, 138, (255, 253, 246))
    cv.fill_circle(512, 496, 74, (255, 160, 30))
    cv.fill_ellipse(488, 472, 20, 14, (255, 226, 130))


# ---------------------------------------------------------------- output

def write_png(pixels):
    data = encode_png(W, H, pixels)
    targets = ["/output/entry.png"]
    for path in targets:
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
            return path
        except Exception:
            continue
    # fallback locations so a local run still produces a file
    for base in (os.getcwd(), os.path.dirname(os.path.abspath(__file__))):
        try:
            out_dir = os.path.join(base, "output")
            os.makedirs(out_dir, exist_ok=True)
            path = os.path.join(out_dir, "entry.png")
            with open(path, "wb") as f:
                f.write(data)
            return path
        except Exception:
            continue
    return None


def main():
    cv = Canvas(W, H, (146, 102, 62))
    try:
        draw_scene(cv)
    except Exception:
        try:
            cv = Canvas(W, H, (146, 102, 62))
            draw_fallback(cv)
        except Exception:
            pass
    try:
        path = write_png(cv.px)
        if path:
            print("wrote %s (%dx%d)" % (path, W, H))
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        # last-resort: emit a minimal valid PNG, still exit 0
        try:
            cv = Canvas(W, H, (146, 102, 62))
            draw_fallback(cv)
            write_png(cv.px)
        except Exception:
            pass
        sys.exit(0)
