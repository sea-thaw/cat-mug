#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Renders a single 1024x1024 picture: a silver-grey house cat sitting
upright and perfectly calm next to a blue coffee mug it has just knocked
over, staring at the viewer as if nothing happened. The picture is drawn
entirely with Pillow shapes, no network, no randomness, and is saved to
/output/entry.png.
"""
import os

from PIL import Image, ImageDraw, ImageFont

OUT = "/output/entry.png"
SIZE = 1024


def load_font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def speech(draw, box, text, fnt):
    draw.rounded_rectangle(box, radius=28, fill="#ffffff",
                           outline="#3a3a3a", width=4)
    width = draw.textlength(text, font=fnt)
    tx = box[0] + (box[2] - box[0] - width) / 2
    ty = box[1] + (box[3] - box[1]) / 2 - 14
    draw.text((tx, ty), text, font=fnt, fill="#222222")
    draw.polygon([(box[0] + 120, box[3] - 4),
                  (box[0] + 170, box[3] - 4),
                  (box[0] + 110, box[3] + 46)],
                 fill="#ffffff", outline="#3a3a3a")


def main():
    img = Image.new("RGB", (SIZE, SIZE), "#f7ead7")
    d = ImageDraw.Draw(img)

    # Wall above, wooden floor below.
    d.rectangle([0, 0, SIZE, 700], fill="#f7ead7")
    d.rectangle([0, 700, SIZE, SIZE], fill="#c89b6a")
    for y in (760, 830, 905, 975):
        d.line([(0, y), (SIZE, y)], fill="#a87c4e", width=4)
    d.line([(0, 700), (SIZE, 700)], fill="#a87c4e", width=5)

    # Window with daylight in the top-left corner.
    d.rectangle([70, 70, 330, 330], fill="#bfe3f2",
                outline="#8a6b48", width=8)
    d.line([(200, 70), (200, 330)], fill="#8a6b48", width=6)
    d.line([(70, 200), (330, 200)], fill="#8a6b48", width=6)
    d.ellipse([110, 110, 180, 180], fill="#fff3b0")
    d.ellipse([230, 230, 300, 300], fill="#ffffff")
    d.ellipse([250, 250, 315, 315], fill="#ffffff")

    # The cat's defence, in a speech bubble top-right, sized to fit
    # the text instead of clipping it.
    cap_font = load_font(36)
    cap = "It was already like that."
    cap_w = d.textlength(cap, font=cap_font)
    cap_box = [400, 80, 400 + int(cap_w) + 60, 230]
    speech(d, cap_box, cap, cap_font)

    # Spilled coffee pooling on the floor.
    d.ellipse([560, 800, 900, 920], fill="#6b4226")
    d.ellipse([600, 820, 860, 900], fill="#7d4f2c")
    d.ellipse([700, 780, 760, 810], fill="#6b4226")
    d.ellipse([830, 760, 880, 790], fill="#6b4226")

    # The blue mug, tipped on its side, handle up.
    d.rounded_rectangle([620, 700, 800, 800], radius=26,
                        fill="#3f7fbf", outline="#2c5a8a", width=5)
    d.ellipse([620, 700, 700, 800], fill="#2c5a8a")
    d.ellipse([640, 718, 682, 782], fill="#5b3a1e")
    d.arc([780, 715, 850, 785], start=270, end=90,
          fill="#2c5a8a", width=12)

    # Tail curled on the floor to the cat's left, tip visible.
    d.line([(280, 870), (200, 920), (150, 880)], fill="#8d8d98",
           width=30, joint="curve")
    d.ellipse([130, 860, 170, 900], fill="#8d8d98")

    # Sitting body, upright and unbothered.
    d.ellipse([250, 560, 520, 920], fill="#9a9aa5")
    d.ellipse([290, 600, 480, 880], fill="#a8a8b2")
    d.rounded_rectangle([300, 760, 350, 920], radius=22,
                        fill="#8d8d98")
    d.rounded_rectangle([420, 760, 470, 920], radius=22,
                        fill="#8d8d98")
    d.ellipse([295, 890, 355, 930], fill="#c9c9d2")
    d.ellipse([415, 890, 475, 930], fill="#c9c9d2")

    # Head with ears.
    d.polygon([(290, 480), (330, 380), (380, 470)], fill="#9a9aa5")
    d.polygon([(450, 470), (500, 380), (540, 480)], fill="#9a9aa5")
    d.polygon([(310, 460), (335, 405), (360, 455)], fill="#f2a0b5")
    d.polygon([(470, 455), (495, 405), (520, 460)], fill="#f2a0b5")
    d.ellipse([280, 420, 550, 640], fill="#9a9aa5")
    d.ellipse([310, 470, 520, 640], fill="#a8a8b2")

    # Wide green eyes, staring straight at the viewer.
    d.ellipse([340, 500, 400, 545], fill="#ffffff")
    d.ellipse([430, 500, 490, 545], fill="#ffffff")
    d.ellipse([355, 505, 390, 540], fill="#3f7a3a")
    d.ellipse([445, 505, 480, 540], fill="#3f7a3a")
    d.ellipse([367, 515, 382, 530], fill="#1a1a1a")
    d.ellipse([457, 515, 472, 530], fill="#1a1a1a")
    d.ellipse([372, 510, 380, 518], fill="#ffffff")
    d.ellipse([462, 510, 470, 518], fill="#ffffff")

    # Pink nose, little mouth.
    d.polygon([(405, 560), (425, 560), (415, 578)], fill="#e58aa0")
    d.arc([385, 575, 415, 605], start=0, end=180, fill="#5a5a5a",
          width=4)
    d.arc([415, 575, 445, 605], start=0, end=180, fill="#5a5a5a",
          width=4)

    # Whiskers on both cheeks.
    for y0, y1 in ((540, 520), (560, 560), (580, 600)):
        d.line([(300, y0), (180, y1)], fill="#dddddd", width=4)
        d.line([(530, y0), (650, y1)], fill="#dddddd", width=4)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT)
    print(f"wrote {OUT} {img.size}")


if __name__ == "__main__":
    main()
