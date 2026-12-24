#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Renders a single 1024x1024 picture: a silver-grey house cat sitting
upright and perfectly calm next to a blue coffee mug it has just knocked
over, staring at the viewer as if nothing happened.

Pure Python standard library only (zlib + struct write the PNG, shapes
are rasterised by hand). No third-party packages, no network, no
randomness. Output: /output/entry.png.
"""
import os
import struct
import zlib

OUT = "/output/entry.png"
SIZE = 1024


def hexcol(s):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bg * (w * h))

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(c)

    def disc(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int((r * r - dy * dy) ** 0.5) if r * r - dy * dy >= 0 else 0
            for x in range(cx - dx, cx + dx + 1):
                self.px(x, y, c)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px(x, y, c)

    def line(self, x0, y0, x1, y1, c, width=1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        r = max(1, width // 2)
        for i in range(steps + 1):
            t = i / steps
            self.disc(round(x0 + (x1 - x0) * t),
                      round(y0 + (y1 - y0) * t), r, c)

    def ellipse(self, x0, y0, x1, y1, c):
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        rx, ry = (x1 - x0) / 2.0, (y1 - y0) / 2.0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            t = 1.0 - ((y - cy) / ry) ** 2 if ry else 0
            if t < 0:
                continue
            dx = int(rx * (t ** 0.5))
            for x in range(max(0, int(cx) - dx), min(self.w, int(cx) + dx + 1)):
                self.px(x, y, c)

    def ellipse_outline(self, x0, y0, x1, y1, c, width=1):
        import math
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        rx, ry = (x1 - x0) / 2.0, (y1 - y0) / 2.0
        steps = int(2 * math.pi * max(rx, ry)) + 8
        for i in range(steps + 1):
            a = 2 * math.pi * i / steps
            self.disc(round(cx + rx * math.cos(a)),
                      round(cy + ry * math.sin(a)), max(1, width // 2), c)

    def polygon(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                for x in range(max(0, int(xs[j])), min(self.w, int(xs[j + 1]) + 1)):
                    self.px(x, y, c)

    def rounded_rect(self, x0, y0, x1, y1, r, c):
        self.rect(x0 + r, y0, x1 - r, y1, c)
        self.rect(x0, y0 + r, x1, y1 - r, c)
        self.ellipse(x0, y0, x0 + 2 * r, y0 + 2 * r, c)
        self.ellipse(x1 - 2 * r, y0, x1, y0 + 2 * r, c)
        self.ellipse(x0, y1 - 2 * r, x0 + 2 * r, y1, c)
        self.ellipse(x1 - 2 * r, y1 - 2 * r, x1, y1, c)

    def rounded_rect_outline(self, x0, y0, x1, y1, r, c, width=4):
        import math
        self.line(x0 + r, y0, x1 - r, y0, c, width)
        self.line(x0 + r, y1, x1 - r, y1, c, width)
        self.line(x0, y0 + r, x0, y1 - r, c, width)
        self.line(x1, y0 + r, x1, y1 - r, c, width)
        for cx, cy, a0 in ((x0 + r, y0 + r, math.pi),
                           (x1 - r, y0 + r, 1.5 * math.pi),
                           (x0 + r, y1 - r, 0.5 * math.pi),
                           (x1 - r, y1 - r, 0.0)):
            steps = 24
            for i in range(steps + 1):
                a = a0 + (math.pi / 2) * i / steps
                self.disc(round(cx + r * math.cos(a)),
                          round(cy + r * math.sin(a)), max(1, width // 2), c)

    def arc(self, x0, y0, x1, y1, start_deg, end_deg, c, width=4):
        import math
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        rx, ry = (x1 - x0) / 2.0, (y1 - y0) / 2.0
        a0 = math.radians(start_deg)
        a1 = math.radians(end_deg)
        if a1 < a0:
            a1 += 2 * math.pi
        steps = max(8, int((a1 - a0) * max(rx, ry) / 4))
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            p = (round(cx + rx * math.cos(a)), round(cy + ry * math.sin(a)))
            if prev is not None:
                self.line(prev[0], prev[1], p[0], p[1], c, width)
            prev = p


# Tiny 5x7 bitmap font, only the glyphs the bubble text needs.
FONT = {
    ' ': ["....."] * 7,
    '.': [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    'I': [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    't': ["..#..", "..#..", ".###.", "..#..", "..#..", "..#..", ".###."],
    'w': ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#.", "..#.."],
    'a': [".....", ".###.", "....#", ".####", "#...#", "#...#", ".###."],
    's': [".####", "#....", ".###.", "....#", "....#", "#...#", ".###."],
    'l': ["..#..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    'r': [".....", ".##.#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    'e': [".....", ".###.", "#...#", "#####", "#....", "#...#", ".###."],
    'd': ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
    'y': [".....", "#...#", "#...#", ".###.", "..#..", "..#..", ".###."],
    'k': ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    'h': ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"],
}


def draw_text(cv, x, y, text, c, scale=4):
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == '#':
                    cv.rect(cx + col * scale, y + row * scale,
                            cx + (col + 1) * scale - 1,
                            y + (row + 1) * scale - 1, c)
        cx += 6 * scale
    return cx - x


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    cv = Canvas(SIZE, SIZE, hexcol("#f7ead7"))

    # Wall above, wooden floor below.
    cv.rect(0, 0, SIZE, 700, hexcol("#f7ead7"))
    cv.rect(0, 700, SIZE, SIZE, hexcol("#c89b6a"))
    for y in (760, 830, 905, 975):
        cv.line(0, y, SIZE, y, hexcol("#a87c4e"), 4)
    cv.line(0, 700, SIZE, 700, hexcol("#a87c4e"), 5)

    # Window with daylight in the top-left corner.
    cv.rect(70, 70, 330, 330, hexcol("#bfe3f2"))
    cv.line(70, 70, 330, 70, hexcol("#8a6b48"), 8)
    cv.line(70, 330, 330, 330, hexcol("#8a6b48"), 8)
    cv.line(70, 70, 70, 330, hexcol("#8a6b48"), 8)
    cv.line(330, 70, 330, 330, hexcol("#8a6b48"), 8)
    cv.line(200, 70, 200, 330, hexcol("#8a6b48"), 6)
    cv.line(70, 200, 330, 200, hexcol("#8a6b48"), 6)
    cv.ellipse(110, 110, 180, 180, hexcol("#fff3b0"))
    cv.ellipse(230, 230, 300, 300, hexcol("#ffffff"))
    cv.ellipse(250, 250, 315, 315, hexcol("#ffffff"))

    # The cat's defence, in a speech bubble top-right.
    cap = "It was already like that."
    scale = 3
    cap_w = len(cap) * 6 * scale
    cap_box = [400, 80, 400 + cap_w + 60, 230]
    cv.rounded_rect(cap_box[0], cap_box[1], cap_box[2], cap_box[3], 28,
                    hexcol("#ffffff"))
    cv.rounded_rect_outline(cap_box[0], cap_box[1], cap_box[2], cap_box[3],
                            28, hexcol("#3a3a3a"), 4)
    tx = cap_box[0] + 30
    ty = cap_box[1] + (cap_box[3] - cap_box[1] - 7 * scale) // 2
    draw_text(cv, tx, ty, cap, hexcol("#222222"), scale)
    cv.polygon([(cap_box[0] + 120, cap_box[3] - 4),
                (cap_box[0] + 170, cap_box[3] - 4),
                (cap_box[0] + 110, cap_box[3] + 46)],
               hexcol("#ffffff"))
    cv.line(cap_box[0] + 120, cap_box[3] - 4,
            cap_box[0] + 110, cap_box[3] + 46, hexcol("#3a3a3a"), 4)
    cv.line(cap_box[0] + 170, cap_box[3] - 4,
            cap_box[0] + 110, cap_box[3] + 46, hexcol("#3a3a3a"), 4)

    # Spilled coffee pooling on the floor.
    cv.ellipse(560, 800, 900, 920, hexcol("#6b4226"))
    cv.ellipse(600, 820, 860, 900, hexcol("#7d4f2c"))
    cv.ellipse(700, 780, 760, 810, hexcol("#6b4226"))
    cv.ellipse(830, 760, 880, 790, hexcol("#6b4226"))

    # The blue mug, tipped on its side, handle up.
    cv.rounded_rect(620, 700, 800, 800, 26, hexcol("#3f7fbf"))
    cv.ellipse(620, 700, 700, 800, hexcol("#2c5a8a"))
    cv.ellipse(640, 718, 682, 782, hexcol("#5b3a1e"))
    cv.arc(780, 715, 850, 785, 270, 90, hexcol("#2c5a8a"), 12)

    # Tail curled on the floor to the cat's left, tip visible.
    cv.line(280, 870, 200, 920, hexcol("#8d8d98"), 30)
    cv.line(200, 920, 150, 880, hexcol("#8d8d98"), 30)
    cv.ellipse(130, 860, 170, 900, hexcol("#8d8d98"))

    # Sitting body, upright and unbothered.
    cv.ellipse(250, 560, 520, 920, hexcol("#9a9aa5"))
    cv.ellipse(290, 600, 480, 880, hexcol("#a8a8b2"))
    cv.rounded_rect(300, 760, 350, 920, 22, hexcol("#8d8d98"))
    cv.rounded_rect(420, 760, 470, 920, 22, hexcol("#8d8d98"))
    cv.ellipse(295, 890, 355, 930, hexcol("#c9c9d2"))
    cv.ellipse(415, 890, 475, 930, hexcol("#c9c9d2"))

    # Head with ears.
    cv.polygon([(290, 480), (330, 380), (380, 470)], hexcol("#9a9aa5"))
    cv.polygon([(450, 470), (500, 380), (540, 480)], hexcol("#9a9aa5"))
    cv.polygon([(310, 460), (335, 405), (360, 455)], hexcol("#f2a0b5"))
    cv.polygon([(470, 455), (495, 405), (520, 460)], hexcol("#f2a0b5"))
    cv.ellipse(280, 420, 550, 640, hexcol("#9a9aa5"))
    cv.ellipse(310, 470, 520, 640, hexcol("#a8a8b2"))

    # Wide green eyes, staring straight at the viewer.
    cv.ellipse(340, 500, 400, 545, hexcol("#ffffff"))
    cv.ellipse(430, 500, 490, 545, hexcol("#ffffff"))
    cv.ellipse(355, 505, 390, 540, hexcol("#3f7a3a"))
    cv.ellipse(445, 505, 480, 540, hexcol("#3f7a3a"))
    cv.ellipse(367, 515, 382, 530, hexcol("#1a1a1a"))
    cv.ellipse(457, 515, 472, 530, hexcol("#1a1a1a"))
    cv.ellipse(372, 510, 380, 518, hexcol("#ffffff"))
    cv.ellipse(462, 510, 470, 518, hexcol("#ffffff"))

    # Pink nose, little mouth.
    cv.polygon([(405, 560), (425, 560), (415, 578)], hexcol("#e58aa0"))
    cv.arc(385, 575, 415, 605, 0, 180, hexcol("#5a5a5a"), 4)
    cv.arc(415, 575, 445, 605, 0, 180, hexcol("#5a5a5a"), 4)

    # Whiskers on both cheeks.
    for y0, y1 in ((540, 520), (560, 560), (580, 600)):
        cv.line(300, y0, 180, y1, hexcol("#dddddd"), 4)
        cv.line(530, y0, 650, y1, hexcol("#dddddd"), 4)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    n = write_png(cv, OUT)
    print(f"wrote {OUT} {(SIZE, SIZE)} {n} bytes")


if __name__ == "__main__":
    main()
