#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot hoists its first lopsided sourdough.

Fully procedural, deterministic, self-contained. Draws one 1024x1024 PNG.
"""
import hashlib
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

W = H = 1024
rng = random.Random(20261214)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def blob_points(cx, cy, rx, ry, wobble, phase=0.0, n=72, squash_bottom=0.0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1.0 + wobble * math.sin(3 * a + phase) + 0.5 * wobble * math.sin(5 * a + phase * 2)
        x = cx + rx * r * math.cos(a)
        y = cy + ry * r * math.sin(a)
        if math.sin(a) > 0:
            y -= squash_bottom * math.sin(a) ** 2
        pts.append((x, y))
    return pts


def soft_ellipse(base, box, color, blur=18):
    lay = layer()
    d = ImageDraw.Draw(lay)
    d.ellipse(box, fill=color)
    base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur)))


def thick_line(d, pts, fill, width):
    d.line(pts, fill=fill, width=width, joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = width / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def curve(p0, p1, p2, n=28):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def flour_puff(base, cx, cy, scale, alpha=150):
    lay = layer()
    d = ImageDraw.Draw(lay)
    for dx, dy, r in [(-70, 10, 55), (-25, -22, 68), (35, -15, 62), (80, 14, 48), (0, 22, 72)]:
        d.ellipse([cx + (dx - r) * scale, cy + (dy - r * 0.72) * scale,
                   cx + (dx + r) * scale, cy + (dy + r * 0.72) * scale],
                  fill=(255, 252, 244, alpha))
    base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(16)))


def draw_kitchen(img):
    d = ImageDraw.Draw(img)
    # warm wall gradient
    for y in range(800):
        t = y / 800
        d.line([(0, y), (W, y)], fill=lerp((255, 214, 160), (248, 176, 118), t) + (255,))
    # sun glow upper left
    soft_ellipse(img, [-260, -300, 560, 420], (255, 236, 180, 150), 90)
    d = ImageDraw.Draw(img)

    # arched window, left
    d.rounded_rectangle([52, 58, 330, 470], 90, fill=(146, 84, 52, 255))
    d.rounded_rectangle([72, 78, 310, 450], 76, fill=(255, 190, 110, 255))
    for y in range(84, 446):
        t = (y - 78) / 372
        d.line([(78, y), (304, y)], fill=lerp((255, 224, 150), (244, 138, 92), t) + (255,))
    # distant hills + sun in window (clipped roughly by inner frame redraw)
    d.ellipse([196, 128, 282, 214], fill=(255, 246, 196, 255))
    d.polygon([(78, 450), (78, 350), (170, 300), (250, 356), (304, 322), (304, 450)],
              fill=(196, 106, 84, 255))
    d.polygon([(78, 450), (78, 398), (180, 356), (304, 404), (304, 450)],
              fill=(154, 84, 74, 255))
    d.rounded_rectangle([72, 78, 310, 450], 76, outline=(146, 84, 52, 255), width=16)
    d.line([(191, 82), (191, 448)], fill=(146, 84, 52, 255), width=12)
    d.line([(76, 264), (306, 264)], fill=(146, 84, 52, 255), width=12)
    d.rounded_rectangle([40, 448, 344, 482], 12, fill=(170, 102, 62, 255))
    # plant on sill
    d.polygon([(112, 448), (122, 404), (176, 404), (186, 448)], fill=(188, 84, 58, 255))
    d.rectangle([116, 394, 182, 410], fill=(214, 104, 70, 255))
    for ang, ln in [(-70, 62), (-38, 78), (-8, 88), (24, 76), (55, 58)]:
        ex = 149 + ln * math.sin(math.radians(ang))
        ey = 398 - ln * math.cos(math.radians(ang))
        thick_line(d, curve((149, 400), ((149 + ex) / 2, (400 + ey) / 2 - 14), (ex, ey)),
                   (74, 138, 84, 255), 11)
        d.ellipse([ex - 17, ey - 24, ex + 17, ey + 10], fill=(92, 160, 96, 255))

    # shelves right with jars
    for sy in (150, 300):
        d.rounded_rectangle([742, sy, 990, sy + 20], 8, fill=(146, 84, 52, 255))
        d.polygon([(770, sy + 20), (792, sy + 20), (770, sy + 52)], fill=(120, 66, 42, 255))
        d.polygon([(940, sy + 20), (962, sy + 20), (962, sy + 52)], fill=(120, 66, 42, 255))
    jars = [(766, 62, 52, 88, (238, 196, 120)), (832, 48, 58, 102, (222, 120, 84)),
            (904, 70, 50, 80, (150, 186, 150)), (772, 216, 56, 84, (238, 220, 180)),
            (846, 202, 52, 98, (196, 110, 92)), (914, 222, 54, 78, (240, 190, 110))]
    for x, y, w, h, col in jars:
        d.rounded_rectangle([x, y, x + w, y + h], 14, fill=col + (255,))
        d.rounded_rectangle([x - 3, y - 12, x + w + 3, y + 8], 8, fill=(120, 66, 42, 255))
        d.rounded_rectangle([x + 8, y + 16, x + 20, y + h - 16], 6, fill=(255, 244, 220, 130))

    # hanging lamp top centre-right
    d.line([(660, 0), (660, 62)], fill=(90, 58, 44, 255), width=7)
    soft_ellipse(img, [540, 40, 790, 300], (255, 226, 150, 110), 55)
    d = ImageDraw.Draw(img)
    d.polygon([(596, 128), (724, 128), (686, 58), (634, 58)], fill=(64, 122, 118, 255))
    d.ellipse([596, 112, 724, 146], fill=(48, 100, 96, 255))
    d.ellipse([636, 118, 684, 162], fill=(255, 232, 160, 255))

    # tile backsplash band
    d.rectangle([0, 560, W, 800], fill=(244, 190, 140, 255))
    for x in range(0, W + 1, 86):
        d.line([(x, 560), (x, 800)], fill=(226, 160, 112, 255), width=5)
    for y in range(560, 801, 60):
        d.line([(0, y), (W, y)], fill=(226, 160, 112, 255), width=5)
    d.rectangle([0, 552, W, 570], fill=(170, 102, 62, 255))

    # floor
    for y in range(800, H):
        t = (y - 800) / 224
        d.line([(0, y), (W, y)], fill=lerp((196, 112, 76), (158, 82, 58), t) + (255,))
    for i, x in enumerate(range(-200, 1300, 150)):
        d.line([(x, 800), (x + (i - 4) * 46, H)], fill=(140, 72, 50, 255), width=6)
    for y in (856, 924, 992):
        d.line([(0, y), (W, y)], fill=(140, 72, 50, 255), width=6)
    # rug under robot
    d.ellipse([196, 876, 836, 1010], fill=(172, 74, 66, 255))
    d.ellipse([232, 890, 800, 998], fill=(196, 96, 78, 255))
    d.ellipse([286, 904, 746, 984], outline=(244, 196, 140, 255), width=8)


def draw_flour_sack(img):
    d = ImageDraw.Draw(img)
    soft_ellipse(img, [10, 896, 360, 992], (90, 44, 30, 120), 16)
    d = ImageDraw.Draw(img)
    # upright-but-burst sack, tied neck flopped open, flour bursting out top
    d.polygon([(64, 972), (56, 856), (92, 812), (196, 812), (228, 858), (222, 972)],
              fill=(234, 210, 170, 255))
    d.polygon([(64, 972), (56, 856), (92, 812), (132, 812), (124, 972)],
              fill=(218, 190, 148, 255))
    d.polygon([(92, 812), (116, 764), (150, 792), (182, 758), (196, 812)],
              fill=(246, 228, 192, 255))
    d.polygon(blob_points(146, 796, 62, 30, 0.10, 1.4), fill=(255, 252, 244, 255))
    d.polygon(blob_points(118, 782, 34, 22, 0.12, 4.0), fill=(255, 255, 250, 255))
    # stitched patch + big wheat emblem
    d.rounded_rectangle([84, 842, 202, 952], 14, outline=(196, 158, 108, 255), width=5)
    thick_line(d, [(143, 942), (143, 856)], (186, 132, 66, 255), 8)
    for i in range(4):
        yy = 928 - i * 21
        thick_line(d, curve((143, yy), (116, yy - 8), (108, yy - 32)), (204, 150, 72, 255), 10)
        thick_line(d, curve((143, yy), (170, yy - 8), (178, yy - 32)), (204, 150, 72, 255), 10)
    d.ellipse([132, 838, 154, 872], fill=(214, 162, 82, 255))
    # flour avalanche down the front + spill mound in front
    d.polygon([(196, 812), (238, 880), (268, 952), (216, 972), (206, 884)],
              fill=(255, 252, 244, 240))
    d.polygon(blob_points(292, 954, 104, 38, 0.05, 1.2), fill=(255, 252, 244, 255))
    d.polygon(blob_points(272, 938, 64, 28, 0.06, 3.1), fill=(255, 255, 250, 255))
    # scoop half-buried in the spill
    thick_line(d, [(338, 940), (404, 912)], (140, 148, 156, 255), 14)
    d.ellipse([288, 914, 364, 964], fill=(172, 180, 188, 255))
    d.ellipse([298, 912, 354, 946], fill=(255, 252, 244, 255))


def draw_robot(img):
    # contact shadow + flour puddle
    soft_ellipse(img, [252, 884, 784, 992], (80, 38, 28, 140), 20)
    d = ImageDraw.Draw(img)
    d.polygon(blob_points(512, 950, 232, 42, 0.07, 0.7), fill=(255, 250, 240, 225))
    d.polygon(blob_points(448, 938, 118, 28, 0.08, 2.4), fill=(255, 255, 250, 235))

    # legs + shoes in flour
    for cx in (414, 614):
        d.rounded_rectangle([cx - 34, 838, cx + 34, 922], 26, fill=(52, 104, 104, 255))
        d.ellipse([cx - 78, 900, cx + 84, 962], fill=(64, 122, 118, 255))
        d.ellipse([cx - 78, 900, cx + 84, 940], fill=(84, 146, 140, 255))
        d.polygon(blob_points(cx - 6, 912, 62, 20, 0.08, cx), fill=(255, 252, 244, 230))

    # body (teal enamel, pear shaped)
    body = blob_points(512, 712, 218, 196, 0.015, 0.4, squash_bottom=26)
    d.polygon(body, fill=(64, 138, 132, 255))
    soft_ellipse(img, [330, 540, 560, 860], (150, 220, 204, 90), 46)
    soft_ellipse(img, [560, 620, 780, 940], (28, 80, 80, 90), 50)
    d = ImageDraw.Draw(img)
    d.polygon(body, outline=(36, 92, 90, 255), width=7)

    # apron
    d.polygon([(404, 612), (620, 612), (664, 872), (360, 872)], fill=(255, 244, 222, 255))
    d.polygon([(404, 612), (470, 612), (452, 872), (360, 872)], fill=(246, 230, 200, 255))
    d.line([(404, 612), (620, 612), (664, 872), (360, 872), (404, 612)],
           fill=(214, 188, 150, 255), width=6, joint="curve")
    # apron straps + bow
    thick_line(d, curve((430, 618), (452, 548), (486, 528)), (232, 120, 92, 255), 17)
    thick_line(d, curve((594, 618), (572, 548), (538, 528)), (232, 120, 92, 255), 17)
    d.polygon([(512, 872), (448, 842), (452, 896)], fill=(232, 120, 92, 255))
    d.polygon([(512, 872), (576, 842), (572, 896)], fill=(232, 120, 92, 255))
    d.ellipse([496, 856, 528, 888], fill=(204, 96, 72, 255))
    # pocket with wooden spoon + heart stitch
    d.rounded_rectangle([446, 742, 578, 838], 18, fill=(250, 236, 206, 255),
                        outline=(214, 188, 150, 255), width=5)
    thick_line(d, [(548, 748), (584, 676)], (170, 102, 62, 255), 15)
    d.ellipse([566, 640, 606, 690], fill=(196, 128, 78, 255))
    d.ellipse([576, 650, 596, 680], fill=(170, 102, 62, 255))
    d.ellipse([468, 756, 514, 800], fill=(232, 120, 92, 255))
    d.ellipse([510, 756, 556, 800], fill=(232, 120, 92, 255))
    d.polygon([(472, 782), (552, 782), (512, 830)], fill=(232, 120, 92, 255))
    # flour handprints + dust on apron
    for cx, cy, s in [(428, 692, 0.72), (606, 720, 0.6), (512, 652, 0.5)]:
        d.ellipse([cx - 20 * s, cy - 16 * s, cx + 20 * s, cy + 22 * s],
                  fill=(255, 255, 250, 185))
        for fx in (-22, -8, 7, 21):
            d.ellipse([cx + fx * s - 7 * s, cy - 42 * s, cx + fx * s + 7 * s, cy - 14 * s],
                      fill=(255, 255, 250, 185))
    for _ in range(46):
        x = rng.uniform(380, 650)
        y = rng.uniform(626, 862)
        r = rng.uniform(3, 11)
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(255, 255, 250, 170))

    # arms raised (drawn before head so shoulders tuck behind)
    for sx, hx, hy, bend in [(356, 306, 330, 268), (668, 724, 300, 756)]:
        pts = curve((sx, 636), (bend, 486), (hx, hy), 36)
        thick_line(d, pts, (36, 92, 90, 255), 62)
        thick_line(d, pts, (84, 156, 148, 255), 46)
        # elbow joint ring
        ex, ey = pts[18]
        d.ellipse([ex - 25, ey - 25, ex + 25, ey + 25], fill=(240, 176, 92, 255))
        d.ellipse([ex - 13, ey - 13, ex + 13, ey + 13], fill=(64, 122, 118, 255))
        # flour smears on arm
        for t in (0.3, 0.55, 0.8):
            px, py = pts[int(t * 36)]
            d.polygon(blob_points(px, py, 30, 18, 0.12, px), fill=(255, 252, 244, 200))

    # head: big cream dome with teal rim
    soft_ellipse(img, [330, 316, 710, 620], (120, 60, 40, 90), 24)
    d = ImageDraw.Draw(img)
    d.ellipse([316, 300, 708, 612], fill=(64, 138, 132, 255))
    d.ellipse([332, 314, 692, 596], fill=(255, 240, 216, 255))
    soft_ellipse(img, [356, 320, 560, 500], (255, 255, 246, 120), 40)
    d = ImageDraw.Draw(img)
    # ear knobs
    for cx in (316, 708):
        d.ellipse([cx - 26, 436, cx + 26, 488], fill=(240, 176, 92, 255))
        d.ellipse([cx - 13, 449, cx + 13, 475], fill=(204, 128, 62, 255))
    # antenna with tiny wheat sprig (pride!)
    thick_line(d, curve((512, 312), (512, 268), (540, 240)), (90, 100, 104, 255), 11)
    d.ellipse([526, 222, 556, 252], fill=(255, 196, 84, 255))
    d.ellipse([534, 230, 548, 244], fill=(255, 232, 160, 255))

    # face screen
    d.rounded_rectangle([384, 362, 640, 556], 84, fill=(44, 58, 66, 255))
    d.rounded_rectangle([396, 374, 628, 544], 76, fill=(58, 76, 84, 255))
    soft_ellipse(img, [400, 370, 560, 470], (140, 200, 200, 60), 34)
    d = ImageDraw.Draw(img)

    # ONE glowing eye, squinting with pride, looking up at the loaf
    soft_ellipse(img, [404, 372, 620, 536], (255, 196, 84, 165), 34)
    d = ImageDraw.Draw(img)
    # eye white as happy squint crescent
    d.pieslice([424, 386, 600, 524], 180, 360, fill=(255, 246, 220, 255))
    d.pieslice([424, 386, 600, 524], 180, 360, outline=(30, 40, 46, 255), width=7)
    # iris peeking up under the lid
    d.ellipse([470, 398, 554, 482], fill=(255, 176, 64, 255))
    d.ellipse([492, 410, 532, 458], fill=(52, 36, 28, 255))
    d.ellipse([504, 418, 520, 434], fill=(255, 255, 250, 255))
    # proud squinting lid sweeping down
    d.pieslice([416, 368, 608, 498], 180, 360, fill=(58, 76, 84, 255))
    thick_line(d, curve((430, 456), (512, 398), (594, 456)), (255, 214, 120, 255), 18)
    # proud eyebrow arc
    thick_line(d, curve((444, 388), (512, 354), (580, 388)), (255, 240, 216, 255), 14)

    # cheeks, tiny open smile, flour dusted face
    d.ellipse([402, 478, 462, 516], fill=(244, 140, 120, 200))
    d.ellipse([562, 478, 622, 516], fill=(244, 140, 120, 200))
    d.pieslice([470, 484, 554, 556], 15, 165, fill=(255, 240, 216, 255))
    d.pieslice([486, 502, 538, 548], 0, 180, fill=(196, 96, 84, 255))
    for cx, cy, rx, ry in [(392, 360, 40, 24), (636, 392, 34, 28), (420, 574, 44, 18),
                           (612, 570, 40, 18), (512, 330, 64, 22)]:
        d.polygon(blob_points(cx, cy, rx, ry, 0.14, cx + cy), fill=(255, 255, 250, 225))
    for _ in range(30):
        x = rng.uniform(348, 680)
        y = rng.uniform(322, 592)
        if 384 < x < 640 and 362 < y < 556:
            continue
        r = rng.uniform(3, 9)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 250, 190))
    # sweat-drop of effort + sparkle of pride
    d.polygon([(656, 356), (640, 392), (672, 392)], fill=(150, 214, 230, 255))
    d.ellipse([640, 380, 672, 408], fill=(150, 214, 230, 255))
    for cx, cy, s in [(372, 338, 20), (664, 470, 15)]:
        d.polygon([(cx, cy - s), (cx + s * 0.28, cy - s * 0.28), (cx + s, cy),
                   (cx + s * 0.28, cy + s * 0.28), (cx, cy + s),
                   (cx - s * 0.28, cy + s * 0.28), (cx - s, cy),
                   (cx - s * 0.28, cy - s * 0.28)], fill=(255, 224, 130, 255))


def draw_loaf_and_board(img):
    d = ImageDraw.Draw(img)
    # board shadow on head
    soft_ellipse(img, [300, 286, 730, 380], (100, 54, 36, 90), 22)
    d = ImageDraw.Draw(img)

    # wooden board, tilted, loaf sliding toward the low right end
    board = [(168, 300), (836, 238), (862, 282), (196, 348)]
    d.polygon(board, fill=(186, 128, 78, 255))
    d.polygon([(168, 300), (836, 238), (846, 256), (180, 320)], fill=(214, 156, 100, 255))
    for t in (0.22, 0.48, 0.74):
        y0 = 300 + (348 - 300) * t
        y1 = 238 + (282 - 238) * t
        d.line([(186, y0), (844, y1)], fill=(160, 104, 62, 160), width=5)
    for gx, gy in [(300, 306), (520, 282), (700, 264)]:
        d.ellipse([gx - 26, gy - 7, gx + 26, gy + 7], outline=(160, 104, 62, 170), width=4)
    d.line(board + [board[0]], fill=(128, 80, 46, 255), width=7, joint="curve")
    # flour dusting on board
    for _ in range(26):
        x = rng.uniform(210, 820)
        y = 322 - (x - 168) * 0.082 + rng.uniform(-8, 14)
        r = rng.uniform(4, 14)
        d.ellipse([x - r, y - r * 0.45, x + r, y + r * 0.45], fill=(255, 252, 244, 190))

    # hands gripping board underside
    for hx, hy in [(306, 330), (724, 300)]:
        d.ellipse([hx - 46, hy - 30, hx + 46, hy + 42], fill=(84, 156, 148, 255))
        for fx in (-30, -10, 10, 30):
            d.ellipse([hx + fx - 13, hy - 44, hx + fx + 13, hy - 6], fill=(84, 156, 148, 255))
        d.polygon(blob_points(hx, hy + 8, 34, 18, 0.12, hx), fill=(255, 252, 244, 205))

    # THE LOAF: huge, lopsided -- proud dome left, right flank collapsing
    # and drooping far past the board edge like it is sliding off.
    loaf = []
    for i in range(41):
        t = i / 40
        x = 226 + 574 * t
        # peak shifted left, long slump toward the right
        y = 276 - 224 * math.sin(math.pi * (0.04 + 0.66 * t)) + 58 * t * t
        loaf.append((x, y))
    loaf += [(826, 214), (860, 292), (846, 378), (792, 428), (736, 404),
             (726, 340), (688, 300)]
    for i in range(20, -1, -1):
        t = i / 20
        loaf.append((226 + 466 * t, 300 - 42 * t))
    d.polygon(loaf, fill=(208, 134, 64, 255))
    # crust shading: dark base + droop, golden crown light
    soft_ellipse(img, [220, 220, 870, 450], (148, 80, 36, 115), 44)
    soft_ellipse(img, [250, 30, 660, 220], (255, 208, 130, 140), 50)
    soft_ellipse(img, [700, 240, 880, 450], (138, 72, 32, 110), 40)
    d = ImageDraw.Draw(img)
    d.line(loaf + [loaf[0]], fill=(138, 76, 34, 255), width=7, joint="curve")
    # collapse fold lines on the droop + a tear where it folds
    for pts in [curve((800, 262), (836, 336), (794, 402)),
                curve((748, 292), (776, 352), (740, 394)),
                curve((700, 268), (724, 318), (700, 356))]:
        thick_line(d, pts, (156, 88, 40, 210), 8)
    thick_line(d, curve((724, 318), (772, 344), (816, 340)), (250, 226, 182, 255), 17)
    # dough drip strand from the droop tip
    thick_line(d, curve((796, 416), (804, 446), (792, 464)), (238, 196, 140, 255), 17)
    d.ellipse([772, 456, 812, 498], fill=(238, 196, 140, 255))
    # scoring: three big opened crescents following the dome
    for cx, cy, ln, ang in [(346, 162, 118, -24), (490, 128, 136, -15), (622, 148, 112, -4)]:
        dx = ln / 2 * math.cos(math.radians(ang))
        dy = ln / 2 * math.sin(math.radians(ang))
        pts = curve((cx - dx, cy - dy), (cx, cy - 26), (cx + dx, cy + dy))
        thick_line(d, pts, (158, 90, 40, 255), 26)
        thick_line(d, pts, (246, 220, 174, 255), 17)
        thick_line(d, pts, (255, 240, 206, 255), 7)
    # sparse flour dusting (soft patches, not polka dots) + cracks
    for cx, cy, rx, ry in [(306, 216, 42, 14), (556, 188, 52, 15), (694, 222, 36, 12)]:
        d.polygon(blob_points(cx, cy, rx, ry, 0.16, cx), fill=(255, 244, 222, 78))
    for pts in [curve((286, 244), (338, 262), (386, 254)),
                curve((540, 222), (596, 238), (644, 226))]:
        thick_line(d, pts, (158, 90, 42, 180), 5)
    # steam curls of fresh-baked pride (soft, wide)
    steam = layer()
    sd = ImageDraw.Draw(steam)
    for cx, cy in [(380, 58), (528, 36), (660, 62)]:
        pts = curve((cx, cy + 42), (cx - 34, cy + 10), (cx + 4, cy - 20))
        thick_line(sd, pts, (255, 252, 244, 165), 20)
    img.alpha_composite(steam.filter(ImageFilter.GaussianBlur(9)))


def render():
    img = Image.new("RGBA", (W, H), (255, 214, 160, 255))
    draw_kitchen(img)
    draw_flour_sack(img)
    # flour clouds behind robot
    flour_puff(img, 238, 700, 1.15, 120)
    flour_puff(img, 800, 660, 1.0, 110)
    flour_puff(img, 512, 560, 1.5, 70)
    draw_robot(img)
    draw_loaf_and_board(img)
    # foreground flour puffs + drifting particles
    flour_puff(img, 210, 920, 0.9, 130)
    flour_puff(img, 826, 900, 0.95, 125)
    d = ImageDraw.Draw(img)
    for _ in range(90):
        x = rng.uniform(30, 994)
        y = rng.uniform(60, 960)
        r = rng.uniform(2, 6)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 252, 244, 150))
    # warm vignette
    vig = layer()
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-220, -220, W + 220, H + 220], outline=(120, 56, 32, 120), width=180)
    img.alpha_composite(vig.filter(ImageFilter.GaussianBlur(90)))
    return img.convert("RGB")


def main():
    img = render()
    out_dir = "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        pass
    primary = os.path.join(out_dir, "entry.png")
    img.save(primary, "PNG", optimize=True)
    try:
        local = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
        if os.path.abspath(local) != os.path.abspath(primary):
            img.save(local, "PNG", optimize=True)
    except OSError:
        pass
    with open(primary, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    print(f"wrote {primary} {img.size[0]}x{img.size[1]} sha256={digest}")


if __name__ == "__main__":
    main()
