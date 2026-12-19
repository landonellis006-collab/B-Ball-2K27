#!/usr/bin/env python3
"""Generate desktop/mobile basketball icons using only Python's standard library."""
import math
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W = H = 512
pixels = bytearray(W * H * 4)


def blend(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 4
        pixels[i:i + 4] = bytes((*color, 255))


def segment_distance(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy or 1)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def paint_line(points, color, width):
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        pad = width + 1
        for y in range(max(0, int(min(ay, by) - pad)), min(H, int(max(ay, by) + pad + 1))):
            for x in range(max(0, int(min(ax, bx) - pad)), min(W, int(max(ax, bx) + pad + 1))):
                if segment_distance(x + .5, y + .5, ax, ay, bx, by) < width / 2:
                    blend(x, y, color)


def png_bytes(data, width, height):
    raw = b"".join(b"\0" + data[y * width * 4 : (y + 1) * width * 4] for y in range(height))

    def chunk(kind, payload):
        crc = zlib.crc32(kind + payload) & 0xFFFFFFFF
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", crc)

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">2I5B", width, height, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def resized_pixels(size):
    out = bytearray(size * size * 4)
    for y in range(size):
        sy = min(H - 1, y * H // size)
        for x in range(size):
            sx = min(W - 1, x * W // size)
            src, dst = (sy * W + sx) * 4, (y * size + x) * 4
            out[dst : dst + 4] = pixels[src : src + 4]
    return out


# Rounded, deep-blue app tile.
for y in range(H):
    for x in range(W):
        edge = min(x, y, W - 1 - x, H - 1 - y)
        if edge < 112:
            cx = 112 if x < 112 else 399 if x >= 400 else x
            cy = 112 if y < 112 else 399 if y >= 400 else y
            if math.hypot(x - cx, y - cy) > 112:
                continue
        t = (x + y) / (2 * (W - 1))
        blend(x, y, (int(31 - 22 * t), int(43 - 32 * t), int(58 - 40 * t)))

# Shaded ball, dark seam lines, and the game's signature lime stripe.
for y in range(80, 371):
    for x in range(105, 408):
        d = math.hypot(x - 256, y - 226)
        if d <= 143:
            if d > 137:
                color = (28, 23, 20)
            else:
                light = max(0, 1 - math.hypot(x - 205, y - 175) / 250)
                color = (int(190 + 65 * light), int(91 + 84 * light), int(37 + 64 * light))
            blend(x, y, color)

seam = (36, 25, 18)
paint_line([(118, 226), (394, 226)], seam, 11)
paint_line([(256, 89), (256, 363)], seam, 11)
left, right = [], []
for i in range(80):
    y = 91 + i * 3.42
    curve = math.sin((y - 91) / 272 * math.pi) * 43
    left.append((160 + curve, y))
    right.append((352 - curve, y))
paint_line(left, seam, 11)
paint_line(right, seam, 11)
paint_line([(92, 397), (420, 397)], (196, 255, 69), 12)

# Tiny block lettering avoids dependence on installed fonts.
font = {
    "2": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
}
text, scale, spacing = "2K27", 9, 9
text_width = len(text) * 5 * scale + (len(text) - 1) * spacing
start_x = (W - text_width) // 2
for n, char in enumerate(text):
    for row, bits in enumerate(font[char]):
        for col, bit in enumerate(bits):
            if bit == "1":
                for yy in range(7):
                    for xx in range(7):
                        blend(start_x + n * (5 * scale + spacing) + col * scale + xx,
                              422 + row * scale + yy, (196, 255, 69))

image = png_bytes(pixels, W, H)
(ROOT / "assets" / "icon.png").write_bytes(image)
# Use a classic 32-bit DIB ICO for compatibility with Windows resource editors.
icon_size = 256
icon_pixels = resized_pixels(icon_size)
xor_bitmap = bytearray()
mask_bitmap = bytearray()
for y in range(icon_size - 1, -1, -1):
    row_mask = bytearray(icon_size // 8)
    for x in range(icon_size):
        i = (y * icon_size + x) * 4
        red, green, blue, alpha = icon_pixels[i : i + 4]
        xor_bitmap.extend((blue, green, red, alpha))
        if alpha < 128:
            row_mask[x // 8] |= 1 << (7 - (x % 8))
    mask_bitmap.extend(row_mask)
bitmap = struct.pack(
    "<IiiHHIIiiII", 40, icon_size, icon_size * 2, 1, 32, 0,
    len(xor_bitmap), 0, 0, 0, 0
) + xor_bitmap + mask_bitmap
(ROOT / "assets" / "icon.ico").write_bytes(
    struct.pack("<HHH", 0, 1, 1)
    + struct.pack("<BBBBHHII", 0, 0, 0, 0, 1, 32, len(bitmap), 22)
    + bitmap
)

# Android launcher densities; adaptive icons reference the foreground variants.
for folder, size in [("mipmap-mdpi", 48), ("mipmap-hdpi", 72), ("mipmap-xhdpi", 96),
                     ("mipmap-xxhdpi", 144), ("mipmap-xxxhdpi", 192)]:
    target = ROOT / "android" / "app" / "src" / "main" / "res" / folder
    target.mkdir(parents=True, exist_ok=True)
    icon = png_bytes(resized_pixels(size), size, size)
    for name in ("ic_launcher.png", "ic_launcher_round.png", "ic_launcher_foreground.png"):
        (target / name).write_bytes(icon)
print("Generated Windows and Android launcher icons.")
