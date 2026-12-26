"""The Wisp Open golf card for steady-harbor-67.

A real round, honestly carded: six holes solved in Wisp (sum, fizz,
letters, say, roman, factors), each program's byte count beside its
par, total 2,125 bytes. Design against the busy-card crowd: one
cream scorecard on deep green, a single gold wisp-trail arc to the
flag, huge numerals, nothing decorative that fights the numbers.
Stdlib-only procedural render, 2x supersampled, deterministic
1024x1024 PNG well under 1 MiB. Stroke lettering is drawn from the
glyph table below, so no font files are needed in the sandbox.
"""

import math
import os
import struct
import zlib

S = 2
W = H = 1024
PW, PH = W * S, H * S
buf = bytearray(PW * PH * 3)

GREEN = (13, 74, 44)
GREEN_D = (8, 52, 31)
CREAM = (250, 244, 222)
INK = (24, 38, 30)
GOLD = (232, 178, 60)
RED = (198, 54, 44)
MUTED = (110, 122, 104)
ROW_ALT = (240, 232, 200)


def span(y, x0, x1, c):
    y = int(y)
    if y < 0 or y >= PH:
        return
    x0 = max(0, int(x0))
    x1 = min(PW - 1, int(x1))
    if x1 < x0:
        return
    i = (y * PW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x, y, w, h, c):
    for yy in range(int(y * S), int((y + h) * S)):
        span(yy, x * S, (x + w) * S - 1, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = ((yy / S - cy) / ry) ** 2
        if t > 1:
            continue
        dx = rx * math.sqrt(1 - t)
        span(yy, (cx - dx) * S, (cx + dx) * S, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i] * S, xs[i + 1] * S, c)


def line(x0, y0, x1, y1, w, c):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * S))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, w / 2, c)


# Stroke glyphs on a 4x6 grid: list of polylines per character.
GLYPH = {
    "A": [[(0, 6), (2, 0), (4, 6)], [(1, 4), (3, 4)]],
    "B": [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 1.5), (3, 3), (0, 3)],
          [(3, 3), (4, 4.5), (3, 6), (0, 6)]],
    "C": [[(4, 1), (2, 0), (0, 2), (0, 4), (2, 6), (4, 5)]],
    "D": [[(0, 0), (0, 6)], [(0, 0), (2.5, 0), (4, 2), (4, 4), (2.5, 6), (0, 6)]],
    "E": [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3, 3)]],
    "F": [[(4, 0), (0, 0), (0, 6)], [(0, 3), (3, 3)]],
    "G": [[(4, 1), (2, 0), (0, 2), (0, 4), (2, 6), (4, 6), (4, 3.5), (2.5, 3.5)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(1, 0), (3, 0)], [(2, 0), (2, 6)], [(1, 6), (3, 6)]],
    "K": [[(0, 0), (0, 6)], [(4, 0), (0, 3.5)], [(1.2, 2.8), (4, 6)]],
    "L": [[(0, 0), (0, 6), (4, 6)]],
    "M": [[(0, 6), (0, 0), (2, 3), (4, 0), (4, 6)]],
    "N": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "O": [[(2, 0), (4, 1.5), (4, 4.5), (2, 6), (0, 4.5), (0, 1.5), (2, 0)]],
    "P": [[(0, 6), (0, 0), (3, 0), (4, 1.5), (3, 3), (0, 3)]],
    "R": [[(0, 6), (0, 0), (3, 0), (4, 1.5), (3, 3), (0, 3)], [(2, 3), (4, 6)]],
    "S": [[(4, 1), (2, 0), (0, 1), (0, 2.5), (4, 3.5), (4, 5), (2, 6), (0, 5)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    "U": [[(0, 0), (0, 4.5), (2, 6), (4, 4.5), (4, 0)]],
    "V": [[(0, 0), (2, 6), (4, 0)]],
    "W": [[(0, 0), (1, 6), (2, 2), (3, 6), (4, 0)]],
    "Y": [[(0, 0), (2, 3), (4, 0)], [(2, 3), (2, 6)]],
    "Z": [[(0, 0), (4, 0), (0, 6), (4, 6)]],
    "0": [[(1, 0), (3, 0), (4, 2), (4, 4), (3, 6), (1, 6), (0, 4), (0, 2), (1, 0)]],
    "1": [[(1, 1), (2.5, 0), (2.5, 6)], [(1, 6), (4, 6)]],
    "2": [[(0, 1.5), (1, 0), (3, 0), (4, 1.5), (0, 6), (4, 6)]],
    "3": [[(0, 1), (2, 0), (4, 1.5), (2.5, 3), (4, 4.5), (2, 6), (0, 5)],
          [(2.5, 3), (1, 3)]],
    "4": [[(3, 6), (3, 0), (0, 4), (4, 4)]],
    "5": [[(4, 0), (0, 0), (0, 2.5), (3, 2.5), (4, 4), (3, 6), (0, 5.5)]],
    "6": [[(4, 1), (2, 0), (0, 2), (0, 4.5), (2, 6), (4, 5), (4, 3.5),
           (2, 3), (0, 4)]],
    "7": [[(0, 0), (4, 0), (1.5, 6)]],
    "8": [[(2, 3), (0.5, 1.5), (1.5, 0), (2.5, 0), (3.5, 1.5), (2, 3),
           (0.5, 4.5), (1.5, 6), (2.5, 6), (3.5, 4.5), (2, 3)]],
    "9": [[(0, 5), (2, 6), (4, 4), (4, 1.5), (2, 0), (0, 1), (0, 2.5),
           (2, 3), (4, 2)]],
    "-": [[(0.5, 3), (3.5, 3)]],
    ",": [[(2.2, 5), (1.6, 6.4)]],
    ".": [[(2, 5.8), (2, 6)]],
    " ": [],
}


def text_width(s, h):
    return len(s) * h * 5 / 6 - h / 6


def text(x, y, s, h, c, weight=None, align="left"):
    w = weight if weight else max(2.0, h / 7)
    if align == "center":
        x -= text_width(s, h) / 2
    elif align == "right":
        x -= text_width(s, h)
    sc = h / 6
    for ch in s.upper():
        for stroke in GLYPH.get(ch, []):
            for i in range(len(stroke) - 1):
                line(x + stroke[i][0] * sc, y + stroke[i][1] * sc,
                     x + stroke[i + 1][0] * sc, y + stroke[i + 1][1] * sc,
                     w, c)
        x += 5 * sc


ROWS = [
    (1, "ADD WHAT YOU CAN", 173, 170),
    (2, "FIZZ BY THE RULES", 328, 234),
    (3, "LETTER COUNT", 390, 227),
    (4, "LOOK AND SAY", 274, 250),
    (5, "ROMAN SUM", 552, 406),
    (8, "PRIME FACTORS", 408, 315),
]


def draw():
    rect(0, 0, W, H, GREEN_D)
    rect(28, 28, W - 56, H - 56, GREEN)
    rect(52, 52, W - 104, H - 104, CREAM)
    # Header band
    rect(52, 52, W - 104, 196, GREEN)
    text(512, 84, "THE WISP OPEN", 76, CREAM, 11, "center")
    text(512, 182, "BYTES ARE STROKES", 34, GOLD, 5, "center")
    # Wisp trail: dotted gold arc ending at a flag
    for i in range(26):
        t = i / 25
        x = 120 + 700 * t
        y = 232 - 150 * math.sin(math.pi * t) + 8 * t
        if i % 2 == 0:
            ellipse(x, y, 5, 5, GOLD)
    ellipse(120, 232, 11, 11, CREAM)
    line(838, 240, 838, 158, 6, CREAM)
    poly([(838, 158), (884, 172), (838, 188)], RED)
    ellipse(838, 244, 26, 7, GREEN_D)
    # Golfer line
    text(96, 286, "STEADY-HARBOR-67", 40, INK, 6)
    rect(716, 276, 212, 58, RED)
    text(822, 290, "6 HOLES", 34, CREAM, 5, "center")
    # Column heads
    text(96, 366, "HOLE", 28, MUTED, 4)
    text(800, 366, "BYTES", 28, MUTED, 4, "right")
    text(928, 366, "PAR", 28, MUTED, 4, "right")
    line(96, 408, 928, 408, 4, GOLD)
    # Rows
    y = 420
    for idx, (hole, name, byts, par) in enumerate(ROWS):
        if idx % 2 == 0:
            rect(76, y - 8, 872, 64, ROW_ALT)
        ellipse(128, y + 24, 26, 26, GREEN)
        text(128, y + 8, str(hole), 32, CREAM, 5, "center")
        text(182, y + 8, name, 32, INK, 4.8)
        text(792, y - 2, str(byts), 52, INK, 7.5, "right")
        text(928, y + 8, str(par), 34, MUTED, 5, "right")
        y += 68
    # Total band
    rect(76, y + 8, 872, 88, GREEN)
    text(116, y + 32, "TOTAL", 42, GOLD, 6)
    text(760, y + 20, "2,125", 62, CREAM, 9, "right")
    text(928, y + 38, "BYTES", 30, GOLD, 4.5, "right")
    text(512, 940, "EVERY BYTE IS A STROKE", 28, MUTED, 4.2, "center")


def png_bytes():
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        for xx in range(W):
            r = g = b = 0
            for dy in range(S):
                base = ((yy * S + dy) * PW + xx * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            n = S * S
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    assert len(data) <= 1024 * 1024, len(data)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
