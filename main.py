#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Draws one square picture (1024x1024) of a house cat sitting calmly beside
a freshly knocked-over coffee mug, acting completely innocent, and writes
it to /output/entry.png. Pure Pillow drawing, no network, deterministic.
"""
import os

from PIL import Image, ImageDraw, ImageFont

OUT = "/output/entry.png"
SIZE = 1024


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def main():
    img = Image.new("RGB", (SIZE, SIZE), (250, 238, 220))
    d = ImageDraw.Draw(img)

    # Wall and floor
    d.rectangle([0, 0, SIZE, 640], fill=(247, 233, 205))
    d.rectangle([0, 640, SIZE, SIZE], fill=(196, 148, 98))
    for y in range(640, SIZE, 64):
        d.line([(0, y), (SIZE, y)], fill=(172, 124, 78), width=3)
    # Window with morning light, top left
    d.rectangle([60, 60, 340, 380], fill=(255, 255, 255))
    d.rectangle([72, 72, 328, 368], fill=(186, 222, 240))
    d.ellipse([130, 110, 230, 210], fill=(255, 236, 150))
    d.line([(200, 72), (200, 368)], fill=(255, 255, 255), width=12)
    d.line([(72, 220), (328, 220)], fill=(255, 255, 255), width=12)
    # Framed picture on the wall, top right
    d.rectangle([700, 90, 950, 300], fill=(120, 84, 50))
    d.rectangle([720, 110, 930, 280], fill=(232, 210, 170))
    d.ellipse([790, 150, 860, 220], fill=(255, 220, 130))
    d.polygon([(790, 220), (860, 220), (825, 170)], fill=(90, 140, 90))

    # Rug under the scene
    d.ellipse([90, 700, 934, 980], fill=(178, 80, 80))
    d.ellipse([130, 730, 894, 950], fill=(205, 105, 105))

    # Spilled coffee puddle (under and around the tipped mug)
    d.ellipse([560, 800, 920, 930], fill=(94, 58, 28))
    d.ellipse([600, 820, 880, 910], fill=(122, 76, 36))
    d.ellipse([700, 780, 760, 810], fill=(94, 58, 28))
    d.ellipse([820, 770, 860, 795], fill=(94, 58, 28))
    d.ellipse([880, 830, 920, 855], fill=(94, 58, 28))

    # Tipped-over mug, lying on its side, handle up
    # Body: rounded rectangle rotated by drawing an ellipse-ended shape
    d.rounded_rectangle([600, 830, 830, 920], radius=40, fill=(52, 120, 175))
    d.rounded_rectangle([600, 830, 830, 920], radius=40, outline=(30, 80, 130), width=5)
    d.ellipse([800, 838, 840, 912], fill=(30, 80, 130))  # mug opening (dark)
    d.ellipse([806, 848, 834, 902], fill=(20, 55, 95))
    # Handle
    d.arc([770, 800, 870, 920], start=270, end=90, fill=(30, 80, 130), width=14)
    # Coffee drips from the mug mouth
    d.ellipse([845, 880, 865, 900], fill=(94, 58, 28))
    d.ellipse([860, 905, 875, 920], fill=(94, 58, 28))
    # Spoon beside the mug
    d.line([(560, 880), (520, 950)], fill=(180, 180, 180), width=10)
    d.ellipse([500, 930, 545, 975], fill=(200, 200, 200))

    # Cat: silver-grey house cat sitting upright, left of the mug
    # Tail curled around the paws
    d.arc([180, 830, 480, 970], start=0, end=180, fill=(150, 150, 158), width=34)
    # Body
    d.ellipse([190, 520, 470, 900], fill=(168, 168, 176))
    d.ellipse([210, 540, 450, 880], fill=(185, 185, 192))
    # Chest patch
    d.ellipse([250, 600, 410, 900], fill=(238, 238, 240))
    # Stripes on the back
    for x0 in (220, 280, 340, 400):
        d.arc([x0, 520, x0 + 60, 640], start=180, end=360, fill=(120, 120, 128), width=8)
    # Back paws
    d.ellipse([200, 850, 300, 910], fill=(238, 238, 240))
    d.ellipse([360, 850, 460, 910], fill=(238, 238, 240))
    # Front legs / paws placed neatly together
    d.rounded_rectangle([255, 700, 315, 890], radius=25, fill=(185, 185, 192))
    d.rounded_rectangle([345, 700, 405, 890], radius=25, fill=(185, 185, 192))
    d.ellipse([250, 860, 320, 905], fill=(238, 238, 240))
    d.ellipse([340, 860, 410, 905], fill=(238, 238, 240))
    # Head
    d.ellipse([200, 300, 460, 540], fill=(168, 168, 176))
    d.ellipse([220, 320, 440, 520], fill=(185, 185, 192))
    # Ears
    d.polygon([(215, 350), (245, 240), (305, 330)], fill=(168, 168, 176))
    d.polygon([(240, 330), (255, 265), (290, 320)], fill=(232, 150, 160))
    d.polygon([(445, 350), (415, 240), (355, 330)], fill=(168, 168, 176))
    d.polygon([(420, 330), (405, 265), (370, 320)], fill=(232, 150, 160))
    # Face: wide innocent eyes staring straight at the viewer
    d.ellipse([255, 400, 325, 460], fill=(255, 255, 255))
    d.ellipse([335, 400, 405, 460], fill=(255, 255, 255))
    d.ellipse([278, 418, 312, 452], fill=(40, 120, 70))
    d.ellipse([348, 418, 382, 452], fill=(40, 120, 70))
    d.ellipse([288, 428, 302, 442], fill=(10, 10, 10))
    d.ellipse([358, 428, 372, 442], fill=(10, 10, 10))
    d.ellipse([268, 408, 280, 420], fill=(255, 255, 255))
    d.ellipse([338, 408, 350, 420], fill=(255, 255, 255))
    # Pink nose and mouth
    d.polygon([(318, 480), (342, 480), (330, 498)], fill=(232, 120, 140))
    d.arc([300, 495, 330, 525], start=0, end=180, fill=(90, 90, 96), width=4)
    d.arc([330, 495, 360, 525], start=0, end=180, fill=(90, 90, 96), width=4)
    # Whiskers
    for y0, y1 in ((470, 450), (490, 490), (510, 530)):
        d.line([(200, y0), (280, y1)], fill=(240, 240, 240), width=4)
        d.line([(460, y0), (380, y1)], fill=(240, 240, 240), width=4)
    # A few coffee drips on the cat's paw (it definitely did not do it)
    d.ellipse([290, 880, 306, 896], fill=(94, 58, 28))

    # Caption: the gag, in the cat's voice (bubble sized to the text)
    caption = "It was already like that."
    cfont = font(36)
    tb = d.textbbox((0, 0), caption, font=cfont)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    bx0, by0 = 190, 55
    bx1, by1 = bx0 + tw + 50, by0 + th + 36
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=25, fill=(255, 255, 255))
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=25, outline=(60, 60, 60), width=3)
    d.text((bx0 + 25, by0 + 16), caption, font=cfont, fill=(40, 40, 40))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, "PNG")
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
