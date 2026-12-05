#!/usr/bin/env python3
"""news-image-20261205: one image summing up the world's news of
Saturday 5 December 2026.

Pure Python 3.13 standard library. Draws a 1024x1024 editorial
front page with a manual rasterizer and a manual PNG encoder
(no Pillow, no network, no randomness, no clock): the same bytes
every run.

Layout:
  masthead  "SATURDAY 5 DECEMBER 2026"
  hero      a huge military jet flying low over Havana at sunset,
            crowds on the Malecon looking up
  ticker    12 stories from 5 December 2026, 3 rows x 4 columns
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- canvas
pix = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        pix[i] = c[0]
        pix[i + 1] = c[1]
        pix[i + 2] = c[2]


def fill_rect(x0, y0, x1, y1, c):
    x0 = max(x0, 0)
    y0 = max(y0, 0)
    x1 = min(x1, W)
    y1 = min(y1, H)
    if x0 >= x1 or y0 >= y1:
        return
    row = bytes(c) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        pix[i:i + 3 * (x1 - x0)] = row


def hline(x0, x1, y, c, t=1):
    fill_rect(x0, y, x1, y + t, c)


def line(x0, y0, x1, y1, c, t=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        fill_rect(x0 - t // 2, y0 - t // 2, x0 - t // 2 + t, y0 - t // 2 + t, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_circle(cx, cy, r, c):
    r2 = r * r
    for y in range(cy - r, cy + r + 1):
        dy = y - cy
        dx = int((r2 - dy * dy) ** 0.5)
        fill_rect(cx - dx, y, cx + dx + 1, y + 1, c)


def fill_ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        dy = (y - cy) / ry
        rem = 1.0 - dy * dy
        if rem < 0:
            continue
        dx = int(rx * (rem ** 0.5))
        fill_rect(cx - dx, y, cx + dx + 1, y + 1, c)


def fill_poly(pts, c):
    ys = [p[1] for p in pts]
    y0 = max(min(ys), 0)
    y1 = min(max(ys), H - 1)
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % n]
            if (ay <= y < by) or (by <= y < ay):
                t = (y - ay) / (by - ay)
                xs.append(ax + t * (bx - ax))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, c)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(y0, y1, stops):
    """Vertical gradient through (y, color) stops."""
    for y in range(y0, y1):
        for i in range(len(stops) - 1):
            (ya, ca), (yb, cb) = stops[i], stops[i + 1]
            if ya <= y <= yb:
                t = 0.0 if yb == ya else (y - ya) / (yb - ya)
                fill_rect(0, y, W, y + 1, lerp(ca, cb, t))
                break


# ------------------------------------------------------------------- font
# 5x7 bitmap font, uppercase + digits + the punctuation the page needs.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "&": (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
}


def _adv(scale):
    return 5 * scale + max(1, scale // 2)


def text_w(s, scale):
    if not s:
        return 0
    return len(s) * _adv(scale) - max(1, scale // 2)


def draw_text(x, y, s, scale, c):
    adv = _adv(scale)
    for ch in s:
        g = FONT.get(ch)
        if g:
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == "#":
                        fill_rect(x + col * scale, y + r * scale,
                                  x + col * scale + scale,
                                  y + r * scale + scale, c)
        x += adv


def draw_text_center(cx, y, s, scale, c):
    draw_text(cx - text_w(s, scale) // 2, y, s, scale, c)


def wrap(s, max_chars):
    lines, cur = [], ""
    for w in s.split(" "):
        t = (cur + " " + w) if cur else w
        if len(t) <= max_chars:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ palette
NAVY = (11, 31, 58)
NAVY_LINE = (30, 58, 92)
GOLD = (232, 178, 84)
WHITE = (245, 244, 238)
SOFT = (160, 190, 220)
JET = (200, 210, 220)
JET_DARK = (150, 166, 180)
JET_LINE = (110, 124, 138)
CANOPY = (18, 48, 74)
SKYLINE = (42, 30, 64)
GROUND = (74, 52, 78)
CROWD = (10, 12, 24)
SEA = (16, 120, 134)

BULLETS = [(255, 126, 61), (24, 164, 184), (232, 178, 84), (255, 120, 140)]

TICKERS = [
    "CUBA JET OVER HAVANA",
    "RBI +50BPS TO 6%",
    "4 CHEETAH CUBS IN KUNO",
    "SAROV FIRE KILLS 5",
    "KYIV STRIKES: 25 DEAD",
    "BOLTON JAILED 6 MONTHS",
    "PAPUA TOLL 62",
    "AI PRINCIPLES UNVEILED",
    "GUKESH DRAWS GAME 9",
    "KIM ENDS CHINA VISIT",
    "UN APPEALS $2.8B",
    "EL NINO INTO 2027",
]


# ------------------------------------------------------------------ masthead
def draw_masthead():
    fill_rect(0, 0, W, 118, NAVY)
    hline(0, W, 4, GOLD, 3)
    draw_text_center(512, 16, "THE WORLD IN ONE PICTURE", 2, GOLD)
    draw_text_center(512, 42, "SATURDAY 5 DECEMBER 2026", 6, WHITE)
    draw_text_center(512, 94, "TWELVE STORIES FROM AROUND THE WORLD", 2, SOFT)
    hline(0, W, 114, GOLD, 4)


# ---------------------------------------------------------------------- hero
def draw_sky():
    vgrad(118, 600, [
        (118, (14, 110, 130)),
        (280, (46, 178, 199)),
        (400, (247, 183, 51)),
        (500, (255, 126, 61)),
        (600, (214, 84, 58)),
    ])
    # low sun, right side
    fill_circle(790, 300, 104, (247, 160, 80))
    fill_circle(790, 300, 84, (255, 190, 90))
    fill_circle(790, 300, 64, (255, 233, 168))
    # clouds
    for (cx, cy, rx, ry, c) in [
        (180, 210, 110, 24, (255, 240, 225)),
        (330, 175, 80, 18, (255, 225, 205)),
        (700, 190, 90, 20, (255, 240, 225)),
        (880, 260, 70, 16, (255, 225, 205)),
        (120, 320, 70, 15, (255, 240, 225)),
        (950, 350, 60, 13, (255, 225, 205)),
    ]:
        fill_ellipse(cx, cy, rx, ry, c)
    # birds
    for (bx, by, s) in [(240, 240, 10), (280, 225, 8), (660, 230, 9)]:
        line(bx - s, by, bx, by - 6, (60, 40, 60), 2)
        line(bx, by - 6, bx + s, by, (60, 40, 60), 2)


def draw_jet():
    # afterburner glow + cores (tail, far end, top)
    fill_ellipse(512, 185, 70, 26, (255, 140, 40))
    fill_circle(492, 182, 15, (255, 120, 30))
    fill_circle(532, 182, 15, (255, 120, 30))
    fill_circle(492, 182, 10, (255, 220, 120))
    fill_circle(532, 182, 10, (255, 220, 120))
    # contrails from the wingtips, trailing back and up
    line(150, 452, 88, 296, (245, 245, 240), 4)
    line(170, 486, 118, 340, (245, 245, 240), 3)
    line(874, 452, 936, 296, (245, 245, 240), 4)
    line(854, 486, 906, 340, (245, 245, 240), 3)
    # vertical stabilizers (twin tails)
    fill_poly([(486, 196), (462, 128), (478, 120), (500, 192)], (90, 104, 116))
    fill_poly([(538, 196), (562, 128), (546, 120), (524, 192)], (90, 104, 116))
    # horizontal stabilizers
    fill_poly([(482, 210), (330, 300), (344, 318), (486, 246)], JET_DARK)
    fill_poly([(542, 210), (694, 300), (680, 318), (538, 246)], JET_DARK)
    # main wings, swept back, huge
    fill_poly([(478, 300), (150, 452), (168, 486), (470, 392)], (176, 190, 204))
    fill_poly([(546, 300), (874, 452), (856, 486), (554, 392)], (176, 190, 204))
    # wingtip lights
    fill_circle(152, 468, 6, (220, 40, 40))
    fill_circle(872, 468, 6, (40, 200, 90))
    # underwing stores
    fill_ellipse(300, 440, 26, 8, JET_DARK)
    fill_ellipse(724, 440, 26, 8, JET_DARK)
    # fuselage: narrow tail widening to the nose coming at the viewer
    fill_poly([(488, 180), (536, 180), (560, 300), (588, 420),
               (560, 496), (464, 496), (436, 420), (464, 300)], JET)
    fill_ellipse(512, 470, 48, 34, JET)
    fill_ellipse(512, 492, 30, 14, (70, 84, 96))
    # panel lines
    line(500, 200, 478, 480, JET_LINE, 2)
    line(524, 200, 546, 480, JET_LINE, 2)
    # canopy
    fill_ellipse(512, 320, 24, 52, CANOPY)
    fill_ellipse(505, 300, 8, 20, (140, 200, 230))


def draw_havana():
    # skyline silhouettes along the Malecon
    buildings = [
        (0, 70, 90), (70, 50, 130), (120, 80, 70), (200, 60, 150),
        (260, 90, 100), (350, 55, 170), (405, 75, 110), (480, 60, 140),
        (540, 85, 95), (625, 60, 160), (685, 70, 120), (755, 80, 90),
        (835, 60, 140), (895, 70, 100), (965, 59, 130),
    ]
    for (bx, bw, bh) in buildings:
        fill_rect(bx, 600 - bh, bx + bw, 600, SKYLINE)
        # lit windows, deterministic pattern
        for wy in range(600 - bh + 12, 592, 18):
            for wx in range(bx + 8, bx + bw - 6, 16):
                if ((wx // 16) + (wy // 18)) % 3 == 0:
                    fill_rect(wx, wy, wx + 5, wy + 7, (255, 200, 120))
    # Capitolio dome on the tall block near x 685
    fill_ellipse(720, 480, 35, 30, SKYLINE)
    line(720, 452, 720, 424, SKYLINE, 4)
    fill_circle(720, 422, 4, (255, 200, 120))
    # palm trees
    for px in (150, 920):
        line(px, 600, px, 542, (30, 22, 48), 4)
        for dx, dy in [(-26, -14), (-14, -26), (0, -30), (14, -26), (26, -14)]:
            line(px, 542, px + dx, 542 + dy, (30, 22, 48), 2)
    # sea strip, then the Malecon promenade
    fill_rect(0, 596, W, 622, SEA)
    for wx in range(20, W, 64):
        fill_rect(wx, 606, wx + 26, 609, (220, 245, 245))
    fill_rect(0, 622, W, 690, GROUND)


def draw_crowd():
    # silhouettes on the promenade, looking up, arms raised at the jet
    people = [
        (80, 78, 1), (150, 68, -1), (230, 84, 1), (310, 70, 1),
        (400, 80, -1), (470, 66, 1), (560, 82, -1), (640, 72, 1),
        (730, 78, 1), (820, 68, -1), (910, 82, 1), (970, 70, -1),
    ]
    for (px, ph, side) in people:
        top = 686 - ph
        fill_circle(px, top + 8, 6, CROWD)
        fill_poly([(px - 9, 686), (px - 7, top + 18),
                   (px + 7, top + 18), (px + 9, 686)], CROWD)
        # one arm raised toward the jet
        line(px + 6 * side, top + 26, px + 20 * side, top - 2, CROWD, 3)
        line(px - 6 * side, top + 26, px - 12 * side, top + 6, CROWD, 3)


def draw_hero():
    draw_sky()
    draw_jet()
    draw_havana()
    draw_crowd()


# --------------------------------------------------------------------- ticker
def draw_ticker():
    fill_rect(0, 690, W, H, NAVY)
    hline(0, W, 690, GOLD, 4)
    draw_text(24, 706, "THE DAY IN BRIEF", 2, GOLD)
    right = "ALL REPORTED 5 DECEMBER 2026"
    draw_text(W - 24 - text_w(right, 2), 706, right, 2, WHITE)
    hline(0, W, 736, NAVY_LINE, 2)
    rows = [744, 836, 928]
    for y in (836, 928):
        hline(0, W, y, NAVY_LINE, 2)
    for x in (256, 512, 768):
        fill_rect(x, 744, x + 2, 1016, NAVY_LINE)
    for i, item in enumerate(TICKERS):
        col = i % 4
        row = i // 4
        cell_x = col * 256
        mid = rows[row] + 44
        lines = wrap(item, 19)
        total = len(lines) * 18
        y = mid - total // 2 + 2
        fill_rect(cell_x + 16, mid - 5, cell_x + 26, mid + 5, BULLETS[i % 4])
        for ln in lines:
            draw_text(cell_x + 34, y, ln, 2, WHITE)
            y += 18


# ------------------------------------------------------------------------ png
def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pix[y * stride:(y + 1) * stride]

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw_masthead()
    draw_hero()
    draw_ticker()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png_bytes())


if __name__ == "__main__":
    main()
