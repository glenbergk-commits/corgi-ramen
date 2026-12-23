#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Painter for "Corgi Astronaut Slurping Ramen in Zero Gravity".

The whole scene is drawn with Pillow from fixed coordinates only:
no randomness, no clocks, no external assets, so every run writes
a byte-identical PNG.  The picture is painted at four times its
final size and downscaled once at the end, which keeps every edge
smooth without giving up determinism.

The scene, in one breath: a corgi in a tiny astronaut suit has
tipped its instant-ramen cup in zero gravity, and the noodles have
escaped as one long wavy ribbon.  The dog floats after it, helmet
on, chopsticks stretched out, tongue out, face set in total
concentration -- and the ribbon curls just past the chopstick
tips.  Earth watches through the big round window behind it.
"""

import math
import os
import sys

from PIL import Image, ImageDraw

SS = 4                      # supersampling factor
W = 1024                    # final canvas size
SIZE = W * SS


def X(v):
    """Scale a final-canvas coordinate to the working canvas."""
    return v * SS


# ----------------------------------------------------------------
# small drawing helpers (all take final-canvas coordinates)
# ----------------------------------------------------------------

def ellipse(d, box, **kw):
    d.ellipse([X(box[0]), X(box[1]), X(box[2]), X(box[3])], **kw)


def circle(d, cx, cy, r, **kw):
    ellipse(d, (cx - r, cy - r, cx + r, cy + r), **kw)


def line(d, pts, **kw):
    if "width" in kw:
        kw["width"] = X(kw["width"])
    d.line([(X(x), X(y)) for x, y in pts], **kw)


def poly(d, pts, **kw):
    d.polygon([(X(x), X(y)) for x, y in pts], **kw)


def rrect(d, box, rad, **kw):
    d.rounded_rectangle([X(box[0]), X(box[1]), X(box[2]), X(box[3])],
                        radius=X(rad), **kw)


def thick_path(d, pts, width, color):
    """A smooth thick stroke through pts, round joints and caps."""
    line(d, pts, fill=color, width=width, joint="curve")
    for x, y in (pts[0], pts[-1]):
        circle(d, x, y, width / 2, fill=color)


def blend_over(base, draw_fn):
    """Draw on a throwaway layer and alpha-composite it over base.

    This build of Pillow replaces pixels when a translucent colour
    is drawn directly, so anything that must truly blend -- glass,
    soft shading, glows -- goes through this helper instead.
    """
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(overlay))
    return Image.alpha_composite(base, overlay)


def wave_points(x0, y0, x1, y1, amp, waves, phase=0.0, steps=60):
    """Points along a line that wiggles like a loose noodle."""
    pts = []
    for i in range(steps + 1):
        t = i / steps
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        # wiggle perpendicular to the direction of travel
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy) or 1.0
        px, py = -dy / length, dx / length
        off = amp * math.sin(phase + t * waves * 2 * math.pi)
        off *= 0.35 + 0.65 * math.sin(t * math.pi)  # calm at the ends
        pts.append((x + px * off, y + py * off))
    return pts


# ----------------------------------------------------------------
# colours
# ----------------------------------------------------------------

WALL_TOP = (58, 84, 112)
WALL_BOT = (34, 50, 72)
PANEL = (70, 98, 128)
PANEL_DARK = (44, 64, 88)
SEAM = (24, 36, 54)
SPACE = (8, 12, 38)
EARTH_BLUE = (47, 118, 214)
EARTH_DEEP = (26, 78, 168)
LAND = (74, 168, 92)
LAND_DARK = (52, 138, 78)
SUIT = (244, 246, 248)
SUIT_SHADE = (205, 215, 226)
SUIT_LINE = (150, 165, 182)
ORANGE = (240, 138, 36)
ORANGE_DARK = (206, 106, 22)
FUR = (238, 154, 52)
FUR_DARK = (214, 124, 34)
CREAM = (255, 246, 230)
PINK = (242, 139, 168)
NOSE = (43, 34, 38)
NOODLE = (248, 214, 106)
NOODLE_EDGE = (214, 158, 52)
BROTH = (232, 163, 61)
CUP_RED = (214, 54, 40)


# ----------------------------------------------------------------
# background: cabin wall, panels, a small control box
# ----------------------------------------------------------------

def draw_cabin(img):
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(SIZE):
        t = y / SIZE
        r = int(WALL_TOP[0] + (WALL_BOT[0] - WALL_TOP[0]) * t)
        g = int(WALL_TOP[1] + (WALL_BOT[1] - WALL_TOP[1]) * t)
        b = int(WALL_TOP[2] + (WALL_BOT[2] - WALL_TOP[2]) * t)
        d.line([(0, y), (SIZE, y)], fill=(r, g, b))
    # large quiet panels
    rrect(d, (36, 620, 420, 960), 26, fill=(64, 90, 118, 255))
    rrect(d, (620, 700, 990, 970), 26, fill=(62, 87, 114, 255))
    rrect(d, (700, 36, 985, 210), 26, fill=(60, 85, 112, 255))
    # seams
    line(d, [(0, 618), (1024, 618)], fill=SEAM + (255,), width=3)
    line(d, [(618, 0), (618, 300)], fill=SEAM + (255,), width=3)
    line(d, [(0, 962), (1024, 962)], fill=SEAM + (255,), width=4)
    # rivets
    for cx, cy in [(52, 640), (404, 640), (52, 944), (404, 944),
                   (636, 720), (974, 720), (716, 52), (969, 52)]:
        circle(d, cx, cy, 6, fill=SUIT_LINE + (255,))
        circle(d, cx - 2, cy - 2, 2, fill=(255, 255, 255, 255))
    # control box, top right: three kind lights and a wavy scope
    rrect(d, (792, 66, 968, 196), 18, fill=PANEL_DARK + (235,),
          outline=SUIT_LINE + (200,), width=3)
    for i, col in enumerate([(96, 220, 190), (250, 190, 70), (244, 120, 150)]):
        cx = 826 + i * 52
        circle(d, cx, 100, 13, fill=col + (255,))
        circle(d, cx - 4, 96, 4, fill=(255, 255, 255, 200))
    rrect(d, (812, 128, 948, 178), 8, fill=(16, 30, 44, 255))
    pts = wave_points(822, 153, 938, 153, 10, 2.0, phase=0.6, steps=40)
    line(d, pts, fill=(120, 235, 170, 255), width=3)
    # a loose cable drifting from the ceiling -- zero gravity
    pts = wave_points(700, 0, 760, 120, 16, 1.2, phase=1.2, steps=40)
    line(d, pts, fill=SEAM + (255,), width=7)
    circle(d, 760, 122, 9, fill=ORANGE + (255,))


# ----------------------------------------------------------------
# the big round window, space, stars and Earth
# ----------------------------------------------------------------

STARS = [
    (140, 180, 3), (205, 130, 2), (420, 150, 3), (480, 210, 2),
    (150, 300, 2), (120, 420, 3), (180, 520, 2), (460, 470, 2),
    (500, 330, 3), (390, 90, 2), (90, 250, 2), (520, 130, 2),
    (250, 560, 2), (440, 560, 2), (100, 350, 2), (330, 120, 2),
    (520, 420, 2), (170, 90, 2), (60, 470, 2), (380, 590, 2),
]


def draw_window(img):
    cx, cy = 325, 355
    glass = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    g = ImageDraw.Draw(glass)
    # space disc
    circle(g, cx, cy, 224, fill=SPACE + (255,))
    # Earth
    ex, ey, er = 298, 398, 152
    circle(g, ex, ey, er + 14, fill=(110, 180, 255, 255))
    circle(g, ex, ey, er + 6, fill=(130, 195, 255, 255))
    circle(g, ex, ey, er, fill=EARTH_BLUE + (255,))
    # continents: soft overlapping blobs
    for bx, by, br, col in [
            (240, 330, 52, LAND), (285, 305, 34, LAND), (215, 380, 30, LAND_DARK),
            (350, 460, 46, LAND), (395, 420, 26, LAND_DARK), (255, 470, 28, LAND),
            (330, 330, 22, LAND_DARK), (190, 300, 20, LAND)]:
        circle(g, bx, by, br, fill=col + (255,))

    def soft_touches(gg):
        # star glows, cloud swirls and the night side: these must
        # truly blend, so they arrive on a composited overlay
        for sx, sy, sr in STARS:
            if math.hypot(sx - cx, sy - cy) < 214:
                circle(gg, sx, sy, sr * 2.6, fill=(255, 255, 255, 40))
                circle(gg, sx, sy, sr, fill=(255, 255, 255, 235))
        for bx, by, bw, bh in [(250, 350, 95, 20), (320, 415, 110, 22),
                              (215, 440, 70, 15), (345, 300, 80, 16),
                              (275, 505, 85, 15), (180, 385, 55, 12)]:
            ellipse(gg, (bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2),
                    fill=(255, 255, 255, 110))
        circle(gg, ex + 66, ey + 62, er - 8, fill=(10, 24, 70, 92))

    glass = blend_over(glass, soft_touches)
    # clip everything to the glass circle
    mask = Image.new("L", (SIZE, SIZE), 0)
    md = ImageDraw.Draw(mask)
    circle(md, cx, cy, 224, fill=255)
    img.paste(glass, (0, 0), mask)

    def streak(dd):
        poly(dd, [(215, 160), (300, 160), (190, 420), (140, 420)],
             fill=(255, 255, 255, 26))

    img = blend_over(img, streak)
    d = ImageDraw.Draw(img, "RGBA")
    # frame: outer ring, rim and bolts
    circle(d, cx, cy, 268, outline=(24, 34, 50, 255), width=10)
    circle(d, cx, cy, 258, outline=(168, 184, 200, 255), width=26)
    circle(d, cx, cy, 240, outline=(110, 128, 148, 255), width=8)
    circle(d, cx, cy, 226, outline=(30, 42, 60, 255), width=5)
    for k in range(10):
        a = k * math.tau / 10 + 0.31
        bx, by = cx + 249 * math.cos(a), cy + 249 * math.sin(a)
        circle(d, bx, by, 8, fill=(90, 108, 128, 255))
        circle(d, bx - 3, by - 3, 3, fill=(220, 230, 240, 255))
    return img


# ----------------------------------------------------------------
# the escaped cup of instant ramen, tumbling on its own layer
# ----------------------------------------------------------------

def draw_cup_layer():
    """The cup drawn upright on its own layer; caller rotates it."""
    lw, lh = 380, 420
    layer = Image.new("RGBA", (X(lw), X(lh)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # body: a friendly trapezoid, wider at the top
    poly(d, [(92, 130), (288, 130), (252, 348), (128, 348)],
         fill=(250, 250, 248, 255))
    poly(d, [(92, 130), (150, 130), (140, 348), (128, 348)],
         fill=(226, 228, 230, 255))
    # red band near the top, plain stripes below -- no lettering,
    # the picture carries the joke without words
    poly(d, [(92, 130), (288, 130), (282, 178), (98, 178)],
         fill=CUP_RED + (255,))
    poly(d, [(104, 268), (276, 268), (270, 284), (110, 284)],
         fill=CUP_RED + (200,))
    poly(d, [(112, 302), (268, 302), (264, 314), (116, 314)],
         fill=(90, 150, 200, 200))
    # a paw-print mark in the middle of the cup
    circle(d, 190, 232, 17, fill=ORANGE + (255,))
    for tx, ty in [(162, 208), (183, 200), (205, 208)]:
        ellipse(d, (tx - 8, ty - 10, tx + 8, ty + 10), fill=ORANGE + (255,))
    # rim and the broth surface inside
    ellipse(d, (80, 104, 300, 156), fill=(232, 234, 236, 255))
    ellipse(d, (94, 112, 286, 148), fill=BROTH + (255,))
    ellipse(d, (120, 118, 200, 140), fill=(246, 190, 92, 255))
    # noodles already spilling over the rim, in the cup's own layer
    for i, ph in enumerate((0.0, 1.7, 3.4)):
        pts = wave_points(130 + i * 55, 118, 118 + i * 62, 52,
                          9, 1.4, phase=ph, steps=30)
        thick_path(d, pts, 8, NOODLE_EDGE + (255,))
        thick_path(d, pts, 5, NOODLE + (255,))
    # the peeled foil lid, hanging off one side and fluttering
    poly(d, [(288, 140), (338, 168), (322, 226), (280, 196)],
         fill=(196, 204, 214, 255))
    poly(d, [(288, 140), (338, 168), (330, 190), (284, 168)],
         fill=(222, 230, 238, 255))
    return layer


def paste_rotated(img, layer, center, angle):
    """Rotate a layer (degrees, counter-clockwise) and centre it."""
    rot = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    x = int(X(center[0]) - rot.width / 2)
    y = int(X(center[1]) - rot.height / 2)
    img.paste(rot, (x, y), rot)


# ----------------------------------------------------------------
# the great escape: one long noodle ribbon, loose strands, soup
# ----------------------------------------------------------------

def draw_noodle_ribbon(img):
    d = ImageDraw.Draw(img, "RGBA")
    # the one that got away: a long strand drifting up past the
    # helmet toward the top of the window, curling as it goes
    pts = wave_points(330, 655, 240, 432, 27, 2.6, phase=0.4, steps=90)
    thick_path(d, pts, 10, NOODLE_EDGE + (255,))
    thick_path(d, pts, 7, NOODLE + (255,))
    curl = []
    for i in range(31):
        t = i / 30
        a = math.pi * 0.9 + t * math.pi * 1.5
        curl.append((240 + 24 * math.cos(a) - t * 6,
                     432 + 22 * math.sin(a) + t * 10))
    thick_path(d, curl, 10, NOODLE_EDGE + (255,))
    thick_path(d, curl, 7, NOODLE + (255,))
    # the hero ribbon: out of the cup and ending in a curl that
    # hovers just past the chopstick tips -- close, but not caught
    hero = wave_points(300, 665, 266, 580, 20, 1.8, phase=1.9, steps=60)
    thick_path(d, hero, 15, NOODLE_EDGE + (255,))
    thick_path(d, hero, 10, NOODLE + (255,))
    hcurl = []
    for i in range(31):
        t = i / 30
        a = math.pi * 0.7 + t * math.pi * 1.6
        hcurl.append((262 + 23 * math.cos(a) - t * 4,
                      572 + 21 * math.sin(a) + t * 8))
    thick_path(d, hcurl, 15, NOODLE_EDGE + (255,))
    thick_path(d, hcurl, 10, NOODLE + (255,))


def draw_loose_bits(img):
    """One stray noodle and the floating soup, front and back."""
    d = ImageDraw.Draw(img, "RGBA")
    # a single carefree noodle drifting in the bottom right
    pts = wave_points(838, 838, 934, 870, 14, 1.6, phase=1.1, steps=40)
    thick_path(d, pts, 10, NOODLE_EDGE + (235,))
    thick_path(d, pts, 6, NOODLE + (245,))
    # soup spheres: perfect balls, because surface tension
    for cx, cy, r in [(520, 246, 10), (905, 428, 14), (622, 786, 16),
                      (842, 648, 11), (436, 836, 8), (566, 168, 7),
                      (368, 580, 6), (700, 330, 6)]:
        circle(d, cx, cy, r, fill=BROTH + (215,))
        circle(d, cx, cy, r, outline=(196, 124, 40, 255), width=2)
        circle(d, cx - r * 0.35, cy - r * 0.38, max(2, r * 0.28),
               fill=(255, 240, 200, 235))
    # tiny droplets near the action
    for cx, cy, r in [(300, 560, 4), (272, 500, 3), (352, 700, 4),
                      (410, 560, 3), (205, 380, 4)]:
        circle(d, cx, cy, r, fill=BROTH + (220,))
        circle(d, cx - 1, cy - 1, 1, fill=(255, 240, 200, 255))


# ----------------------------------------------------------------
# the corgi, drawn facing left on its own layer, then floated in
# ----------------------------------------------------------------

def draw_corgi_layer():
    lw, lh = 1000, 760
    layer = Image.new("RGBA", (X(lw), X(lh)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # backpack, behind everything, with a stubby little antenna
    rrect(d, (452, 168, 748, 322), 34, fill=SUIT_SHADE + (255,),
          outline=SUIT_LINE + (255,), width=3)
    rrect(d, (452, 226, 748, 258), 12, fill=ORANGE + (255,))
    line(d, [(700, 168), (742, 104)], fill=SUIT_LINE + (255,), width=7)
    circle(d, 746, 100, 10, fill=CUP_RED + (255,))
    circle(d, 743, 97, 3, fill=(255, 255, 255, 220))

    # tail nub and the two hind legs, trailing behind the body
    circle(d, 792, 336, 24, fill=FUR + (255,))
    circle(d, 792, 336, 24, outline=FUR_DARK + (255,), width=3)
    thick_path(d, [(730, 402), (852, 448)], 52, SUIT + (255,))
    ellipse(d, (836, 420, 916, 482), fill=ORANGE + (255,),
            outline=ORANGE_DARK + (255,), width=3)
    thick_path(d, [(716, 332), (818, 248)], 50, SUIT + (255,))
    ellipse(d, (800, 206, 878, 264), fill=ORANGE + (255,),
            outline=ORANGE_DARK + (255,), width=3)

    # the long corgi body, in its little suit
    rrect(d, (330, 292, 802, 482), 92, fill=SUIT + (255,))
    rrect(d, (352, 396, 780, 470), 40, fill=(228, 234, 240, 255))
    rrect(d, (330, 292, 802, 482), 92, outline=SUIT_LINE + (255,), width=3)
    # a side pocket with a tiny paw mark
    rrect(d, (566, 356, 668, 436), 14, fill=(233, 238, 243, 255),
          outline=SUIT_LINE + (255,), width=3)
    circle(d, 617, 404, 10, fill=ORANGE + (220,))
    for tx, ty in [(601, 388), (614, 384), (627, 388)]:
        ellipse(d, (tx - 5, ty - 6, tx + 5, ty + 6), fill=ORANGE + (220,))

    # chest pack: three kind buttons and one honest gauge
    rrect(d, (415, 356, 537, 452), 16, fill=(226, 233, 240, 255),
          outline=SUIT_LINE + (255,), width=3)
    for bx, col in [(440, (214, 74, 62)), (476, (64, 178, 164)),
                    (512, (240, 178, 60))]:
        circle(d, bx, 384, 11, fill=col + (255,))
        circle(d, bx - 4, 380, 3, fill=(255, 255, 255, 200))
    circle(d, 476, 424, 17, fill=(255, 255, 255, 255),
           outline=SUIT_LINE + (255,), width=3)
    line(d, [(476, 424), (486, 413)], fill=NOSE + (255,), width=3)
    circle(d, 476, 424, 3, fill=NOSE + (255,))

    # the tucked front leg, paddling at nothing
    thick_path(d, [(452, 462), (420, 536), (410, 568)], 46, SUIT + (255,))
    circle(d, 416, 540, 25, outline=ORANGE + (255,), width=9)
    ellipse(d, (376, 552, 446, 596), fill=SUIT + (255,),
            outline=SUIT_LINE + (255,), width=3)

    # the reaching front leg and its chopsticks -- the whole joke
    thick_path(d, [(378, 424), (292, 468), (214, 500)], 48, SUIT + (255,))
    circle(d, 250, 486, 27, outline=ORANGE + (255,), width=10)
    ellipse(d, (164, 478, 238, 532), fill=SUIT + (255,),
            outline=SUIT_LINE + (255,), width=3)
    line(d, [(192, 490), (56, 424)], fill=(138, 90, 43, 255), width=7)
    line(d, [(198, 516), (76, 460)], fill=(138, 90, 43, 255), width=7)
    circle(d, 196, 494, 12, fill=CREAM + (255,))

    # collar ring between suit and helmet
    rrect(d, (346, 296, 404, 466), 22, fill=ORANGE + (255,))
    rrect(d, (346, 296, 404, 466), 22, outline=ORANGE_DARK + (255,), width=3)

    # ears first, so the head can sit over their bases; they are
    # kept short enough to stay inside the helmet glass
    poly(d, [(172, 284), (206, 222), (254, 278)], fill=FUR + (255,))
    poly(d, [(272, 276), (310, 218), (354, 284)], fill=FUR + (255,))
    poly(d, [(192, 262), (208, 240), (234, 258)], fill=PINK + (255,))
    poly(d, [(292, 254), (310, 236), (334, 260)], fill=PINK + (255,))

    # head: orange, with the white blaze every corgi deserves
    ellipse(d, (128, 238, 384, 478), fill=FUR + (255,))
    ellipse(d, (172, 296, 302, 478), fill=CREAM + (255,))
    ellipse(d, (140, 372, 302, 478), fill=CREAM + (255,))
    circle(d, 158, 424, 15, fill=(250, 205, 208, 255))
    circle(d, 322, 418, 13, fill=(250, 205, 208, 255))

    # eyes, locked onto the noodles to the left
    for ex, ey, ew, eh in [(210, 330, 23, 29), (300, 322, 20, 26)]:
        ellipse(d, (ex - ew, ey - eh, ex + ew, ey + eh),
                fill=(255, 255, 255, 255))
        ellipse(d, (ex - ew + 3, ey - eh + 7, ex + ew - 13, ey + eh - 3),
                fill=(74, 44, 26, 255))
        circle(d, ex - 8, ey - 8, 7, fill=(255, 255, 255, 255))
        circle(d, ex + 3, ey + 9, 3, fill=(255, 255, 255, 190))
    # eyebrows, raised in total concentration
    d.arc([X(178), X(258), X(252), X(308)], start=195, end=345,
          fill=FUR_DARK + (255,), width=X(7))
    d.arc([X(268), X(250), X(340), X(298)], start=195, end=345,
          fill=FUR_DARK + (255,), width=X(7))

    # nose, open mouth, and the tongue of a dog giving it everything
    ellipse(d, (146, 396, 198, 436), fill=NOSE + (255,))
    circle(d, 160, 407, 5, fill=(255, 255, 255, 190))
    ellipse(d, (150, 434, 218, 480), fill=(122, 48, 44, 255))
    thick_path(d, [(176, 462), (146, 496), (132, 514)], 25, PINK + (255,))
    line(d, [(168, 470), (146, 498)], fill=(214, 100, 130, 255), width=3)

    # the helmet glass must truly blend over the face, so it is
    # composited in; the rim is then drawn solid on top of it
    def glass(dd):
        circle(dd, 256, 350, 148, fill=(200, 230, 255, 30))
        poly(dd, [(168, 270), (206, 226), (230, 238), (190, 284)],
             fill=(255, 255, 255, 105))
        circle(dd, 306, 246, 8, fill=(255, 255, 255, 85))

    layer = blend_over(layer, glass)
    d = ImageDraw.Draw(layer)
    d.arc([X(256 - 148), X(350 - 148), X(256 + 148), X(350 + 148)],
          start=38, end=142, fill=ORANGE + (255,), width=X(17))
    circle(d, 256, 350, 148, outline=(176, 190, 204, 255), width=15)
    circle(d, 256, 350, 157, outline=(110, 128, 148, 255), width=4)
    return layer


# ----------------------------------------------------------------
# assembly
# ----------------------------------------------------------------

def paint():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))
    draw_cabin(img)
    img = draw_window(img)
    paste_rotated(img, draw_cup_layer(), (300, 745), -58)
    draw_noodle_ribbon(img)
    paste_rotated(img, draw_corgi_layer(), (690, 470), 13)
    draw_loose_bits(img)
    return img.convert("RGB").resize((W, W), Image.LANCZOS)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    folder = os.path.dirname(os.path.abspath(out))
    if folder:
        os.makedirs(folder, exist_ok=True)
    paint().save(out, format="PNG")
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
