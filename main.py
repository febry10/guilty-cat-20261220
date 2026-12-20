"""Caught Red-Handed: The Guilty Cat.

Draws one funny image (1024x1024 PNG) of a dramatically guilty orange
tabby cat sitting next to a freshly knocked-over coffee mug, pretending
it had nothing to do with it.  Pure Python 3.13 standard library: the
picture is painted with a tiny scanline rasterizer and the PNG is
encoded by hand with zlib + struct.  No third-party packages, no
network, no randomness -- the output is fully deterministic.

Run:  python3 -P -s main.py
Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
INK = (58, 36, 21)          # dark brown outline
WALL = (247, 231, 206)      # warm cream wall
WALL_SHADE = (238, 216, 183)
FLOOR = (216, 168, 108)     # wood floor
FLOOR_DARK = (190, 140, 82)
FLOOR_LINE = (172, 124, 70)
BASEBOARD = (250, 244, 232)
RUG = (224, 87, 76)         # red rug
RUG_INNER = (242, 165, 65)  # rug border ring
RUG_CREAM = (250, 238, 214)
CAT = (245, 154, 62)        # orange tabby
CAT_DARK = (217, 123, 31)   # tabby stripes
CAT_LIGHT = (253, 235, 210)  # chest / muzzle
EAR_PINK = (242, 160, 160)
NOSE = (232, 122, 122)
EYE_WHITE = (255, 255, 255)
IRIS = (127, 176, 105)      # green eyes
PUPIL = (31, 42, 31)
MUG = (250, 246, 239)       # white mug
MUG_STRIPE = (46, 134, 171)  # teal stripe
COFFEE = (91, 58, 30)       # spilled coffee
COFFEE_LIGHT = (122, 82, 48)
COFFEE_DARK = (66, 40, 20)
SPOON = (192, 196, 202)
BUBBLE = (255, 255, 255)
CAPTION = (58, 36, 21)
SWEAT = (126, 180, 220)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.rows = [bytearray(bytes(bg) * w) for _ in range(h)]

    def span(self, y, x0, x1, color):
        """Fill a horizontal run on row y (clipped)."""
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w, x1)
        if x1 <= x0:
            return
        row = self.rows[y]
        row[x0 * 3:x1 * 3] = bytes(color) * (x1 - x0)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1)):
            self.span(y, x0, x1, color)

    def circle(self, cx, cy, r, color):
        r2 = r * r
        for y in range(max(0, cy - r), min(self.h, cy + r + 1)):
            dy = y - cy
            dx = int((r2 - dy * dy) ** 0.5)
            self.span(y, cx - dx, cx + dx + 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(max(0, cy - ry), min(self.h, cy + ry + 1)):
            dy = (y - cy) / ry
            t = 1.0 - dy * dy
            if t <= 0:
                continue
            dx = int(rx * (t ** 0.5))
            self.span(y, cx - dx, cx + dx + 1, color)

    def poly(self, pts, color):
        """Scanline fill of a simple polygon (even-odd)."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        ymin, ymax = max(0, min(ys)), min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(ymin, ymax + 1):
            xs = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(y, int(round(xs[i])), int(round(xs[i + 1])) + 1, color)

    def thick_line(self, x0, y0, x1, y1, w, color):
        """A line of width w with round caps, drawn as polygon + circles."""
        import math
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        if length == 0:
            self.circle(x0, y0, w // 2, color)
            return
        nx, ny = -dy / length * w / 2.0, dx / length * w / 2.0
        self.poly([
            (int(x0 + nx), int(y0 + ny)), (int(x1 + nx), int(y1 + ny)),
            (int(x1 - nx), int(y1 - ny)), (int(x0 - nx), int(y0 - ny)),
        ], color)
        self.circle(x0, y0, w // 2, color)
        self.circle(x1, y1, w // 2, color)

    def polyline(self, pts, w, color):
        for i in range(len(pts) - 1):
            self.thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], w, color)

    def rounded_rect(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color)

    def ring_ellipse(self, cx, cy, rx, ry, w, color):
        """Stroked ellipse outline, drawn as a closed thick polyline."""
        import math
        pts = []
        steps = 90
        for i in range(steps + 1):
            a = math.pi * 2 * i / steps
            pts.append((int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a))))
        self.polyline(pts, w, color)


# ---------------------------------------------------------------- bitmap font
# 5x7 glyphs, '#' = on. Only the glyphs the caption needs.
FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "I": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "'": ("  #  ", "  #  ", "  #  ", "     ", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
}


def draw_text(cv, text, x, y, scale, color):
    """Draw text with the bitmap font; returns the width in pixels."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, cell in enumerate(row):
                if cell == "#":
                    cv.rect(cx + gx * scale, y + gy * scale,
                            cx + (gx + 1) * scale, y + (gy + 1) * scale, color)
        cx += 6 * scale
    return cx - x


def text_width(text, scale):
    return len(text) * 6 * scale - scale


# ---------------------------------------------------------------- scene
def draw_scene(cv):
    # ---- wall and floor
    cv.rect(0, 0, W, 640, WALL)
    # soft wall shading band near the floor
    cv.rect(0, 560, W, 640, WALL_SHADE)
    # baseboard
    cv.rect(0, 620, W, 648, BASEBOARD)
    cv.rect(0, 620, W, 624, (214, 196, 170))
    # floor planks
    cv.rect(0, 648, W, H, FLOOR)
    for py in (730, 812, 894, 976):
        cv.rect(0, py, W, py + 5, FLOOR_LINE)
    # plank seams (staggered vertical joints)
    for (sx, sy) in ((180, 648), (560, 730), (900, 812), (300, 894), (700, 976),
                     (760, 648), (120, 730), (420, 812), (860, 894), (60, 976)):
        cv.rect(sx, sy, sx + 5, sy + 82, FLOOR_LINE)

    # ---- wall decor: clock (top right)
    cv.circle(905, 170, 52, INK)
    cv.circle(905, 170, 44, (255, 255, 255))
    cv.thick_line(905, 170, 905, 140, 6, INK)
    cv.thick_line(905, 170, 928, 178, 6, INK)
    cv.circle(905, 170, 5, INK)

    # ---- rug
    cv.ellipse(560, 872, 400, 118, RUG)
    cv.ring_ellipse(560, 872, 372, 100, 8, RUG_INNER)
    cv.ring_ellipse(560, 872, 330, 82, 5, RUG_CREAM)

    # ---- coffee spill (under and around the fallen mug, reaching the cat)
    cv.ellipse(430, 848, 210, 52, COFFEE)
    cv.ellipse(470, 838, 150, 38, COFFEE_LIGHT)
    cv.ellipse(300, 862, 90, 26, COFFEE)
    cv.ellipse(640, 866, 90, 24, COFFEE)
    cv.ellipse(560, 882, 60, 16, COFFEE_LIGHT)
    cv.ellipse(190, 800, 44, 15, COFFEE)   # bridge from the mug mouth
    # drips trailing toward the cat
    for (dx, dy, dr) in ((700, 890, 10), (730, 906, 7), (756, 922, 5),
                         (250, 910, 8), (210, 932, 6)):
        cv.circle(dx, dy, dr, COFFEE)
    # glossy highlights on the puddle
    cv.ellipse(400, 832, 70, 12, (150, 108, 70))
    cv.ellipse(520, 852, 46, 8, (150, 108, 70))

    # ---- spoon lying in the spill
    cv.thick_line(238, 896, 318, 852, 7, SPOON)
    cv.ellipse(232, 900, 16, 11, SPOON)
    cv.ellipse(232, 900, 11, 7, (150, 155, 165))

    # ---- knocked-over mug, on its side (mouth to the left)
    # handle first: a loop above the body; the body is drawn over its base
    cv.circle(388, 700, 42, INK)
    cv.circle(388, 700, 28, FLOOR)
    # body
    cv.rounded_rect(170, 706, 380, 800, 18, INK)
    cv.rounded_rect(178, 714, 372, 792, 14, MUG)
    # teal stripe around the body
    cv.rect(268, 714, 292, 792, MUG_STRIPE)
    cv.rect(268, 714, 292, 726, (38, 110, 142))
    # rim / open mouth (left end) with coffee inside
    cv.ellipse(180, 753, 16, 38, INK)
    cv.ellipse(180, 753, 11, 30, COFFEE_DARK)
    # coffee still dribbling from the mouth
    cv.ellipse(152, 768, 26, 10, COFFEE)
    cv.ellipse(132, 784, 16, 7, COFFEE)

    # ---- the guilty cat (centre-right, sitting upright, facing viewer)
    cx = 660
    # body: haunch base + torso (head sits on top of the torso)
    cv.ellipse(cx, 840, 168, 100, INK)
    cv.ellipse(cx, 840, 158, 90, CAT)
    cv.ellipse(cx, 750, 150, 130, INK)
    cv.ellipse(cx, 750, 140, 120, CAT)
    # chest patch
    cv.ellipse(cx, 780, 82, 105, CAT_LIGHT)
    # body stripes
    cv.thick_line(522, 730, 568, 746, 10, CAT_DARK)
    cv.thick_line(514, 790, 562, 802, 10, CAT_DARK)
    cv.thick_line(798, 730, 752, 746, 10, CAT_DARK)
    cv.thick_line(806, 790, 758, 802, 10, CAT_DARK)

    # tail curled tight across the front of the paws
    cv.polyline([(520, 880), (580, 920), (660, 932), (740, 920), (800, 880)],
                36, INK)
    cv.polyline([(520, 880), (580, 920), (660, 932), (740, 920), (800, 880)],
                26, CAT)
    cv.thick_line(592, 906, 598, 930, 6, CAT_DARK)
    cv.thick_line(726, 906, 720, 930, 6, CAT_DARK)
    # tail tip flicking up at the right
    cv.ellipse(812, 858, 22, 30, INK)
    cv.ellipse(812, 858, 15, 22, CAT)

    # front legs: left paw planted, right paw raised guiltily
    cv.rounded_rect(596, 800, 640, 920, 18, INK)
    cv.rounded_rect(602, 806, 634, 914, 13, CAT)
    cv.ellipse(618, 916, 30, 16, INK)
    cv.ellipse(618, 916, 23, 11, CAT_LIGHT)
    # raised paw: forearm angled up-out, paw hovering with pink pads
    cv.thick_line(705, 790, 775, 690, 44, INK)
    cv.thick_line(705, 790, 775, 690, 34, CAT)
    cv.ellipse(789, 672, 34, 30, INK)
    cv.ellipse(789, 672, 26, 22, CAT_LIGHT)
    cv.circle(781, 666, 6, NOSE)
    cv.circle(797, 666, 6, NOSE)
    cv.circle(789, 680, 7, NOSE)
    # a coffee drip on the raised paw -- the evidence
    cv.circle(809, 646, 7, COFFEE)
    cv.circle(813, 658, 5, COFFEE)

    # ---- head (sits on the torso, overlapping it)
    # ears flattened back (angled outward, low)
    cv.poly([(540, 416), (470, 376), (556, 360)], INK)
    cv.poly([(548, 408), (490, 380), (548, 372)], CAT)
    cv.poly([(546, 400), (508, 382), (540, 378)], EAR_PINK)
    cv.poly([(780, 416), (850, 376), (764, 360)], INK)
    cv.poly([(772, 408), (830, 380), (772, 372)], CAT)
    cv.poly([(774, 400), (812, 382), (780, 378)], EAR_PINK)
    # skull
    cv.circle(cx, 490, 132, INK)
    cv.circle(cx, 490, 122, CAT)
    # forehead stripes
    cv.thick_line(620, 378, 616, 412, 9, CAT_DARK)
    cv.thick_line(660, 376, 660, 412, 9, CAT_DARK)
    cv.thick_line(700, 378, 704, 412, 9, CAT_DARK)
    # cheek fluff / muzzle
    cv.ellipse(cx, 560, 86, 52, CAT_LIGHT)
    cv.ellipse(cx, 572, 66, 34, CAT_LIGHT)

    # ---- the face: huge eyes glancing sideways, worried brows
    # left eye (viewer's left)
    cv.ellipse(598, 488, 40, 46, INK)
    cv.ellipse(598, 488, 34, 40, EYE_WHITE)
    cv.ellipse(586, 492, 20, 30, IRIS)
    cv.ellipse(580, 494, 9, 22, PUPIL)
    cv.circle(578, 480, 6, EYE_WHITE)
    # right eye
    cv.ellipse(722, 488, 40, 46, INK)
    cv.ellipse(722, 488, 34, 40, EYE_WHITE)
    cv.ellipse(710, 492, 20, 30, IRIS)
    cv.ellipse(704, 494, 9, 22, PUPIL)
    cv.circle(702, 480, 6, EYE_WHITE)
    # worried eyebrows: inner ends raised high (classic "caught" look)
    cv.polyline([(556, 432), (580, 416), (606, 412)], 9, INK)
    cv.polyline([(714, 412), (740, 416), (764, 432)], 9, INK)
    # nose + tiny flat "oops" mouth
    cv.poly([(648, 546), (672, 546), (660, 560)], NOSE)
    cv.ellipse(660, 576, 12, 7, INK)
    cv.ellipse(660, 574, 9, 5, CAT_LIGHT)
    # whiskers
    for (sx, sy, ex, ey) in ((560, 552, 500, 538), (562, 566, 502, 566),
                             (564, 580, 506, 594), (760, 552, 820, 538),
                             (758, 566, 818, 566), (756, 580, 814, 594)):
        cv.thick_line(sx, sy, ex, ey, 4, (255, 255, 255))

    # sweat drop of guilt beside the head
    cv.ellipse(818, 390, 16, 24, SWEAT)
    cv.poly([(806, 382), (830, 382), (818, 356)], SWEAT)
    cv.circle(812, 386, 5, (255, 255, 255))

    # ---- speech bubble: "IT WASN'T ME."
    bx0, by0, bx1, by1 = 56, 56, 596, 176
    cv.rounded_rect(bx0, by0, bx1, by1, 26, INK)
    cv.rounded_rect(bx0 + 6, by0 + 6, bx1 - 6, by1 - 6, 20, BUBBLE)
    # bubble tail pointing at the cat's head
    cv.poly([(470, 170), (560, 168), (600, 350)], INK)
    cv.poly([(480, 164), (552, 162), (592, 338)], BUBBLE)
    caption = "IT WASN'T ME."
    scale = 7
    tw = text_width(caption, scale)
    tx = bx0 + (bx1 - bx0 - tw) // 2
    ty = by0 + (by1 - by0 - 7 * scale) // 2
    draw_text(cv, caption, tx, ty, scale, CAPTION)


# ---------------------------------------------------------------- png
def write_png(path, cv):
    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = b"".join(b"\x00" + bytes(row) for row in cv.rows)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    cv = Canvas(W, H, WALL)
    draw_scene(cv)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, cv)
    assert size <= 1_048_576, "entry.png exceeds 1 MiB"
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))


if __name__ == "__main__":
    main()
