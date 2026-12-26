#!/usr/bin/env python3
"""Wordless high-noon standoff: robot vacuum vs one stubborn sock.

Pure standard library. Draws a detailed 1024x1024 PNG programmatically
(no image assets, no text anywhere in the picture) and writes it to
/output/entry.png, falling back safely if that path is unavailable.
"""
import math
import os
import struct
import zlib

W = H = 1024


class Canvas:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, color, alpha=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if alpha >= 1.0:
                self.px[i], self.px[i + 1], self.px[i + 2] = color
            else:
                a = alpha
                self.px[i] = int(self.px[i] * (1 - a) + color[0] * a)
                self.px[i + 1] = int(self.px[i + 1] * (1 - a) + color[1] * a)
                self.px[i + 2] = int(self.px[i + 2] * (1 - a) + color[2] * a)

    def rect(self, x0, y0, x1, y1, color, alpha=1.0):
        for y in range(max(0, int(y0)), min(self.h, int(y1))):
            for x in range(max(0, int(x0)), min(self.w, int(x1))):
                self.set(x, y, color, alpha)

    def vgrad(self, y0, y1, top, bottom, x0=0, x1=None):
        x1 = self.w if x1 is None else x1
        span = max(1, y1 - y0)
        for y in range(max(0, y0), min(self.h, y1)):
            t = (y - y0) / span
            c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
            for x in range(max(0, x0), min(self.w, x1)):
                self.set(x, y, c)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        for y in range(max(0, int(cy - ry)), min(self.h, int(cy + ry) + 1)):
            dy = (y - cy) / ry
            if abs(dy) > 1:
                continue
            dx = rx * math.sqrt(max(0.0, 1 - dy * dy))
            for x in range(max(0, int(cx - dx)), min(self.w, int(cx + dx) + 1)):
                self.set(x, y, color, alpha)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def ring(self, cx, cy, rx, ry, width, color, alpha=1.0):
        for y in range(max(0, int(cy - ry - width)), min(self.h, int(cy + ry + width) + 1)):
            for x in range(max(0, int(cx - rx - width)), min(self.w, int(cx + rx + width) + 1)):
                d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
                if abs(d - 1.0) * min(rx, ry) <= width:
                    self.set(x, y, color, alpha)

    def polygon(self, pts, color, alpha=1.0):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(self.h, int(max(ys)) + 1)):
            nodes = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                for x in range(max(0, int(nodes[i])), min(self.w, int(nodes[i + 1]) + 1)):
                    self.set(x, y, color, alpha)

    def line(self, x0, y0, x1, y1, width, color, alpha=1.0):
        dist = max(1, int(math.hypot(x1 - x0, y1 - y0)))
        r = max(1.0, width / 2)
        for i in range(dist + 1):
            t = i / dist
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, color, alpha)

    def polyline(self, pts, width, color, alpha=1.0):
        for a, b in zip(pts, pts[1:]):
            self.line(a[0], a[1], b[0], b[1], width, color, alpha)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color, alpha=1.0):
        steps = 90
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], width, color, alpha)
            prev = p

    def save_png(self, path):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(tag, data):
            c = struct.pack(">I", len(data)) + tag + data
            return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        png += chunk(b"IEND", b"")
        with open(path, "wb") as f:
            f.write(png)
        return len(png)


# Palette
CREAM = (246, 226, 190)
WALL_D = (232, 198, 154)
WOOD = (176, 118, 72)
WOOD_D = (140, 88, 50)
RUG = (154, 52, 48)
RUG_D = (116, 36, 38)
RUG_CREAM = (240, 214, 166)
TEAL = (38, 110, 116)
INK = (38, 32, 34)
WHITE = (250, 248, 242)
GREY = (205, 210, 214)
GREY_D = (105, 112, 120)
ORANGE = (238, 126, 44)
YELLOW = (250, 196, 64)
RED = (206, 48, 44)
BLUE = (66, 132, 196)
SOCK = (245, 240, 228)
DUST = (214, 196, 168)


def draw_room(c):
    c.vgrad(0, 360, (250, 232, 198), WALL_D)
    c.vgrad(360, H, (196, 138, 84), WOOD_D)
    # floor planks
    for i, y in enumerate(range(392, H, 72)):
        c.line(0, y, W, y, 4, WOOD_D, 0.55)
        for x in range((i * 173) % 340, W, 340):
            c.line(x, y, x - 26, y + 72, 4, WOOD_D, 0.45)
    # baseboard
    c.rect(0, 330, W, 364, (250, 244, 230))
    c.rect(0, 330, W, 338, (214, 192, 160))
    c.rect(0, 356, W, 364, (190, 164, 130))
    # window, top right: high noon sun
    c.rect(688, 42, 968, 292, (120, 82, 54))
    c.rect(706, 60, 950, 274, (168, 216, 238))
    c.vgrad(60, 274, (190, 228, 246), (252, 226, 160), 706, 950)
    c.circle(884, 116, 44, YELLOW)
    c.circle(884, 116, 58, YELLOW, 0.28)
    for a in range(0, 360, 30):
        r = math.radians(a)
        c.line(884 + 62 * math.cos(r), 116 + 62 * math.sin(r),
               884 + 82 * math.cos(r), 116 + 82 * math.sin(r), 7, YELLOW, 0.85)
    c.ellipse(776, 104, 52, 20, WHITE, 0.9)
    c.ellipse(812, 94, 38, 18, WHITE, 0.9)
    c.rect(820, 60, 836, 274, (120, 82, 54))
    c.rect(706, 158, 950, 174, (120, 82, 54))
    # curtains
    c.polygon([(688, 42), (742, 42), (728, 300), (688, 300)], TEAL)
    c.polygon([(968, 42), (922, 42), (938, 300), (968, 300)], TEAL)
    for x in (704, 720):
        c.line(x, 52, x - 6, 292, 5, (26, 82, 88), 0.7)
    # picture frame on wall, left (abstract sun over hills, no letters)
    c.rect(84, 70, 330, 252, (120, 82, 54))
    c.rect(100, 86, 314, 236, (250, 238, 210))
    c.circle(258, 128, 28, ORANGE)
    c.polygon([(100, 236), (180, 158), (250, 236)], TEAL)
    c.polygon([(196, 236), (272, 176), (314, 236)], (70, 140, 110))
    # sunbeam slanting down-left across the rug
    c.polygon([(706, 274), (950, 274), (560, 1024), (120, 1024)], (255, 226, 140), 0.20)
    c.polygon([(760, 274), (880, 274), (470, 1024), (300, 1024)], (255, 236, 170), 0.16)


def draw_rug(c):
    # long dramatic shadows first (drawn on floor, under rug edge glow)
    rug = [(120, 596), (904, 596), (972, 946), (52, 946)]
    c.polygon([(x + 14, y + 18) for x, y in rug], (90, 52, 34), 0.45)
    c.polygon(rug, RUG)
    inner = [(168, 632), (856, 632), (908, 912), (116, 912)]
    c.polygon(inner, RUG_D)
    inner2 = [(206, 662), (818, 662), (858, 884), (166, 884)]
    c.polygon(inner2, RUG)
    # border diamonds
    for x in range(210, 850, 80):
        for y in (614, 928):
            c.polygon([(x, y - 13), (x + 18, y), (x, y + 13), (x - 18, y)], RUG_CREAM)
    for y in range(690, 880, 64):
        for x in (132, 892):
            c.polygon([(x, y - 13), (x + 15, y), (x, y + 13), (x - 15, y)], RUG_CREAM)
    # centre medallion, mostly hidden between the duelists
    c.ring(512, 776, 120, 62, 7, RUG_CREAM, 0.75)
    c.ring(512, 776, 78, 40, 5, YELLOW, 0.7)
    c.polygon([(512, 736), (548, 776), (512, 816), (476, 776)], RUG_CREAM, 0.8)
    # fringe along the front edge
    for x in range(70, 960, 26):
        c.line(x, 946, x - 8, 982, 6, RUG_CREAM, 0.95)
    for x in range(138, 900, 26):
        c.line(x, 596, x + 6, 566, 5, RUG_CREAM, 0.8)


def draw_shadows(c):
    # long western shadows stretching left from both duelists
    c.polygon([(300, 838), (470, 838), (120, 930), (30, 918)], (70, 30, 30), 0.38)
    c.polygon([(700, 852), (820, 852), (430, 946), (360, 930)], (70, 30, 30), 0.34)
    c.ellipse(318, 846, 196, 34, (60, 26, 26), 0.42)
    c.ellipse(756, 858, 118, 26, (60, 26, 26), 0.42)


def draw_vacuum(c):
    cx, cy = 318, 714
    # wheels peeking under the body
    c.ellipse(218, 822, 42, 26, INK)
    c.ellipse(428, 822, 42, 26, INK)
    c.ellipse(218, 820, 18, 12, GREY_D)
    c.ellipse(428, 820, 18, 12, GREY_D)
    # round body, 3/4 view: dark underside, pale shell, glossy top
    c.ellipse(cx, cy + 34, 186, 112, (70, 76, 84))
    c.ellipse(cx, cy + 14, 188, 116, GREY_D)
    c.ellipse(cx, cy, 188, 118, GREY)
    c.ellipse(cx, cy - 16, 172, 100, (228, 232, 236))
    c.ellipse(cx - 52, cy - 52, 96, 46, WHITE, 0.75)
    c.ring(cx, cy - 6, 150, 88, 5, (178, 186, 194), 0.9)
    # front bumper facing the sock (right side), scuffed from past battles
    c.arc(cx, cy + 6, 188, 116, -0.95, 0.95, 30, (88, 96, 106))
    c.arc(cx, cy + 6, 188, 116, -0.95, 0.95, 9, ORANGE)
    for a in (-0.55, -0.15, 0.3, 0.65):
        x = cx + 190 * math.cos(a)
        y = cy + 6 + 118 * math.sin(a)
        c.line(x - 12, y - 6, x + 8, y + 8, 5, (60, 64, 70), 0.8)
    # lidar turret on top, tilted like a cowboy hat
    c.ellipse(cx - 66, cy - 104, 62, 24, GREY_D)
    c.rect(cx - 118, cy - 148, cx - 14, cy - 104, (88, 96, 106))
    c.ellipse(cx - 66, cy - 148, 52, 20, (140, 150, 160))
    c.ellipse(cx - 66, cy - 152, 34, 13, (190, 198, 206))
    c.rect(cx - 112, cy - 140, cx - 20, cy - 124, INK)
    c.circle(cx - 42, cy - 132, 9, RED)
    c.circle(cx - 45, cy - 135, 3, WHITE)
    # little power button + status dots on the shell
    c.circle(cx + 18, cy - 80, 17, WHITE)
    c.ring(cx + 18, cy - 80, 17, 17, 4, GREY_D)
    c.arc(cx + 18, cy - 80, 9, 9, -2.2, 0.9, 4, TEAL)
    c.line(cx + 18, cy - 92, cx + 18, cy - 80, 4, TEAL)
    for i, col in enumerate((TEAL, YELLOW, RED)):
        c.circle(cx + 62 + i * 24, cy - 88, 7, col)
    # angry eye sensors on the front: narrowed red eyes under slanted brows
    for ex, ey in ((cx + 82, cy - 26), (cx + 132, cy - 26)):
        c.ellipse(ex, ey, 24, 20, INK)
        c.circle(ex + 7, ey + 2, 10, RED)
        c.circle(ex + 10, ey - 2, 4, WHITE)
    c.line(cx + 52, cy - 62, cx + 104, cy - 44, 12, INK)
    c.line(cx + 162, cy - 62, cx + 112, cy - 44, 12, INK)
    # gritted grille mouth
    c.arc(cx + 107, cy + 22, 38, 24, 0.25, 2.5, 8, INK)
    for i in range(5):
        x = cx + 82 + i * 14
        c.line(x, cy + 34, x + 3, cy + 48, 4, INK, 0.85)
    # side brush at lower right, bristles fanned like a gunslinger's fingers
    bx, by = cx + 168, cy + 104
    c.circle(bx, by, 22, ORANGE)
    c.circle(bx, by, 11, (190, 84, 26))
    for i, ang in enumerate((-0.95, -0.55, -0.18, 0.2, 0.58, 0.95)):
        length = 96 - abs(i - 2.5) * 9
        ex = bx + length * math.cos(ang)
        ey = by + length * 0.62 * math.sin(ang) + 26
        mid = (bx + (ex - bx) * 0.55, by + (ey - by) * 0.55 - 10)
        c.polyline([(bx, by), mid, (ex, ey)], 10, (250, 214, 120))
        c.circle(ex, ey, 8, (250, 214, 120))
    # a second, smaller brush tucked at the back
    for ang in (2.6, 2.95, 3.3):
        ex = cx - 168 + 62 * math.cos(ang)
        ey = cy + 104 + 40 * math.sin(ang) + 18
        c.line(cx - 168, cy + 104, ex, ey, 8, (250, 214, 120), 0.9)
    c.circle(cx - 168, cy + 104, 16, ORANGE)


def draw_sock(c):
    # One lone sock, standing upright and defiant, toe pointed at the vacuum.
    # Body: vertical leg, heel bulge at back (right), foot/toe jutting left.
    outline = [
        (706, 486), (806, 486), (812, 640), (846, 700), (850, 770),
        (812, 826), (668, 838), (616, 820), (614, 772), (656, 742),
        (700, 726), (700, 640),
    ]
    c.polygon([(x + 7, y + 7) for x, y in outline], (150, 128, 108), 0.55)
    c.polygon(outline, SOCK)
    # soft shading down the back of the leg and under the foot
    c.polygon([(772, 486), (806, 486), (812, 640), (846, 700), (850, 770),
               (812, 826), (772, 830)], (226, 216, 196))
    c.polygon([(616, 800), (812, 812), (812, 826), (668, 838), (616, 820)], (226, 216, 196))
    # heel patch
    c.ellipse(812, 756, 38, 52, (232, 222, 200))
    # toe cap in red, rounded, aimed at the vacuum
    c.ellipse(642, 800, 36, 40, RED)
    c.polygon([(642, 762), (666, 756), (670, 838), (642, 838)], RED)
    c.line(664, 758, 668, 836, 6, (160, 34, 32))
    c.ellipse(626, 784, 10, 16, (240, 110, 100), 0.8)
    # striped cuff at the top, slightly flopped with attitude
    c.polygon([(700, 470), (812, 462), (806, 540), (706, 546)], BLUE)
    c.polygon([(702, 492), (810, 485), (808, 512), (704, 518)], YELLOW)
    c.polygon([(704, 524), (807, 518), (806, 540), (706, 546)], RED)
    for x in range(716, 806, 16):
        c.line(x, 468, x - 2, 542, 4, (40, 70, 120), 0.45)
    # ribbed leg lines
    for x in (722, 744, 766):
        c.line(x, 552, x, 712, 4, (214, 204, 184), 0.8)
    # determined face on the leg: narrowed eyes, flat unimpressed mouth
    for ex in (730, 776):
        c.ellipse(ex, 606, 17, 20, WHITE)
        c.circle(ex - 5, 610, 8, INK)
        c.circle(ex - 8, 606, 3, WHITE)
    c.line(706, 574, 748, 588, 11, INK)   # brows slanting down toward centre
    c.line(800, 574, 760, 588, 11, INK)
    c.line(732, 662, 776, 662, 8, INK)    # flat mouth: not moving
    c.line(732, 662, 724, 654, 7, INK)
    c.ellipse(706, 640, 16, 10, (246, 170, 150), 0.75)  # flushed cheeks
    c.ellipse(802, 640, 16, 10, (246, 170, 150), 0.75)
    # tiny arms crossed in defiance (drawn over the leg)
    c.line(698, 674, 792, 718, 24, (176, 158, 132))
    c.line(698, 674, 792, 718, 16, SOCK)
    c.line(808, 670, 714, 722, 24, (176, 158, 132))
    c.line(808, 670, 714, 722, 16, (240, 232, 214))
    c.circle(794, 720, 14, SOCK)
    c.circle(712, 724, 14, (240, 232, 214))
    c.ring(794, 720, 14, 14, 3, (176, 158, 132))
    c.ring(712, 724, 14, 14, 3, (176, 158, 132))
    # sweat drop flying off: brave, but nervous
    c.polygon([(852, 540), (876, 596), (828, 596)], BLUE)
    c.circle(852, 596, 24, BLUE)
    c.ellipse(843, 590, 7, 12, (190, 224, 248))
    c.polygon([(664, 520), (682, 562), (646, 562)], BLUE, 0.9)
    c.circle(664, 562, 18, BLUE, 0.9)
    # ground grip: little dust scuffs under the toe
    for x, y in ((620, 848), (660, 856), (716, 850)):
        c.ellipse(x, y, 26, 8, DUST, 0.8)


def draw_dust(c):
    # tumbleweed dust ball rolling between the duelists
    tx, ty = 552, 716
    c.ellipse(tx, ty + 44, 62, 14, (60, 26, 26), 0.35)
    for r, a0 in ((46, 0.2), (38, 1.1), (30, 2.0), (22, 0.6)):
        c.arc(tx, ty, r, r * 0.82, a0, a0 + 4.4, 6, (196, 168, 126), 0.95)
    for ang in (0.3, 1.2, 2.1, 3.0, 3.9, 4.8, 5.6):
        c.line(tx, ty, tx + 50 * math.cos(ang), ty + 42 * math.sin(ang), 5, (176, 146, 104), 0.9)
    c.circle(tx - 14, ty - 10, 7, (230, 214, 182))
    c.circle(tx + 18, ty + 8, 6, (230, 214, 182))
    # dust puffs kicked up around both, and motion streaks
    puffs = [(486, 846, 34), (452, 822, 24), (584, 852, 28), (612, 824, 20),
             (150, 842, 30), (880, 838, 26), (508, 724, 18), (566, 700, 14)]
    for x, y, r in puffs:
        c.circle(x, y, r, DUST, 0.55)
        c.circle(x - r // 3, y - r // 3, r // 2, (238, 226, 200), 0.6)
    for y, x0, x1 in ((660, 520, 592), (700, 536, 606), (748, 500, 566)):
        c.line(x0, y, x1, y, 7, WHITE, 0.55)
    # spark of tension where their gazes meet
    sx, sy = 540, 612
    c.polygon([(sx, sy - 44), (sx + 13, sy - 13), (sx + 46, sy), (sx + 13, sy + 13),
               (sx, sy + 44), (sx - 13, sy + 13), (sx - 46, sy), (sx - 13, sy - 13)], YELLOW)
    c.circle(sx, sy, 10, ORANGE)
    # dashed sight-lines locking eyes
    for i in range(4):
        x = 486 + i * 34
        c.line(x, 640 - i * 4, x + 18, 638 - i * 4, 5, INK, 0.35)


def render():
    c = Canvas()
    draw_room(c)
    draw_rug(c)
    draw_shadows(c)
    draw_vacuum(c)
    draw_sock(c)
    draw_dust(c)
    draw_brush(c)
    return c


def main():
    c = render()
    try:
        os.makedirs("/output", exist_ok=True)
        c.save_png("/output/entry.png")
    except Exception:
        try:
            c.save_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"))
        except Exception:
            pass


def draw_brush(c):
    # redrawn last so the bristle "fingers" stay readable over the dust
    bx, by = 486, 818
    for i, ang in enumerate((-1.05, -0.68, -0.32, 0.05, 0.42, 0.8)):
        length = 104 - abs(i - 2.5) * 8
        ex = bx + length * math.cos(ang)
        ey = by + length * 0.66 * math.sin(ang) + 20
        mid = (bx + (ex - bx) * 0.55, by + (ey - by) * 0.55 - 12)
        c.polyline([(bx, by), mid, (ex, ey)], 13, (196, 140, 52))
        c.polyline([(bx, by), mid, (ex, ey)], 8, (252, 220, 130))
        c.circle(ex, ey, 8, (252, 220, 130))
    c.circle(bx, by, 23, ORANGE)
    c.circle(bx, by, 11, (190, 84, 26))
    c.circle(bx - 4, by - 4, 4, WHITE, 0.8)


if __name__ == "__main__":
    main()
