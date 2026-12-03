#!/usr/bin/env python3
"""news-image-20261203: sum up Thursday 3 December 2026's world news in one image.

Writes /output/entry.png (1024x1024 PNG, stdlib only, no network, deterministic).

Layout: a newspaper front page. Masthead names the day prominently, the lead
story is Warren Buffett's death, then the biggest stories of the day in
cards, and an "ALSO TODAY" strip for the rest.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette ---
PAPER = (247, 242, 231)   # warm newsprint
INK = (22, 22, 22)        # near-black ink
RED = (163, 29, 29)       # headline red
BLUE = (30, 78, 121)      # steel blue
GREY = (110, 105, 95)     # muted grey
LIGHT = (232, 226, 212)   # card background
WHITE = (255, 255, 255)
GOLD = (176, 141, 58)     # Buffett accent

# ------------------------------------------------------------- 5x7 font -----
# Each glyph is 7 rows of 5 cells; '#' = ink, '.' = empty.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
}

CHAR_W, CHAR_H = 6, 7  # advance and height in font units


def text_width(s, scale):
    return len(s) * CHAR_W * scale


# ------------------------------------------------------------- canvas -------
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg[0] for _ in range(w * h * 3))
        # fill properly (bytearray init above is wrong for multi-channel)
        buf = bytearray(w * h * 3)
        for i in range(w * h):
            buf[i * 3] = bg[0]
            buf[i * 3 + 1] = bg[1]
            buf[i * 3 + 2] = bg[2]
        self.px = buf

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                else:
                    if abs(d - r * r) <= r:
                        self.set(xx, yy, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, c)
            cx += CHAR_W * scale
        return cx

    def text_center(self, y, s, scale, c, cx=W // 2):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns list of lines."""
        words = s.upper().split(' ')
        lines, cur = [], ''
        for wd in words:
            trial = wd if not cur else cur + ' ' + wd
            if text_width(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, scale, max_w, c, leading=None):
        lines = self.wrap(s, scale, max_w)
        lh = leading if leading is not None else CHAR_H * scale + scale
        for i, ln in enumerate(lines):
            self.text(x, y + i * lh, ln, scale, c)
        return y + len(lines) * lh


# ------------------------------------------------------------- icons --------
def icon_bust(cv, x, y, s):
    """Silhouette bust of a suited man (Buffett). s = box size."""
    cx, cy = x + s // 2, y + s // 2
    cv.circle(cx, cy - s // 6, s // 5, INK)                       # head
    # shoulders / suit
    for yy in range(cy, y + s):
        half = int((yy - cy) * 0.9) + s // 6
        cv.hline(max(x, cx - half), yy, min(2 * half, s), INK)
    # white shirt triangle + tie
    cv.fill_rect(cx - 2, cy + s // 12, 4, s // 6, WHITE)
    cv.line(cx, cy + s // 12, cx, y + s - 4, RED)
    cv.fill_rect(cx - 3, cy + s // 12, 6, 4, RED)


def icon_explosion(cv, x, y, s):
    """Blast star over a building."""
    cx, cy = x + s // 2, y + s // 2
    cv.fill_rect(x + s // 6, y + s // 2, s * 2 // 3, s // 2, INK)
    for k in range(4):
        cv.fill_rect(x + s // 4 + k * s // 6, y + s // 2 + 3, 3, s // 3, PAPER)
    for ang in range(0, 360, 30):
        import math
        r1 = s // 4
        r2 = s // 2 if ang % 60 == 0 else s // 3
        x1 = cx + int(r1 * math.cos(math.radians(ang)))
        y1 = cy - s // 4 + int(r1 * math.sin(math.radians(ang)))
        x2 = cx + int(r2 * math.cos(math.radians(ang)))
        y2 = cy - s // 4 + int(r2 * math.sin(math.radians(ang)))
        cv.line(x1, y1, x2, y2, RED)
    cv.circle(cx, cy - s // 4, s // 8, RED)


def icon_flags(cv, x, y, s):
    """Two flags on poles (China / North Korea meeting)."""
    cv.vline(x + s // 4, y + s // 8, s * 3 // 4, INK, 3)
    cv.vline(x + s * 3 // 4, y + s // 8, s * 3 // 4, INK, 3)
    cv.fill_rect(x + s // 4 + 3, y + s // 8, s // 3, s // 4, RED)
    cv.fill_rect(x + s * 3 // 4 - s // 3 - 3, y + s // 8, s // 3, s // 4, RED)
    cv.circle(x + s // 4 + 3 + s // 6, y + s // 8 + s // 8, 4, GOLD)
    cv.circle(x + s * 3 // 4 - 3 - s // 6, y + s // 8 + s // 8, 4, WHITE)
    cv.line(x + s // 4, y + s * 7 // 8, x + s // 2, y + s * 5 // 8, INK)
    cv.line(x + s * 3 // 4, y + s * 7 // 8, x + s // 2, y + s * 5 // 8, INK)


def icon_boat(cv, x, y, s):
    """Small boat on waves."""
    cv.fill_rect(x + s // 6, y + s // 3, s * 2 // 3, s // 6, INK)
    cv.line(x + s // 6, y + s // 3, x + s // 3, y + s // 2, INK)
    cv.line(x + s * 5 // 6, y + s // 3, x + s * 2 // 3, y + s // 2, INK)
    cv.vline(x + s // 2, y + s // 8, s // 4, INK, 3)
    cv.fill_rect(x + s // 2 + 3, y + s // 8, s // 4, s // 5, RED)
    for k, yy in enumerate((y + s * 2 // 3, y + s * 5 // 6)):
        for xx in range(x, x + s, 8):
            cv.line(xx, yy, xx + 4, yy + 3, BLUE)


def icon_capitol(cv, x, y, s):
    """Capitol dome."""
    cx = x + s // 2
    cv.circle(cx, y + s // 3, s // 4, INK)
    cv.fill_rect(x + s // 6, y + s // 3, s * 2 // 3, s // 6, INK)
    for k in range(5):
        cv.fill_rect(x + s // 5 + k * s // 7, y + s // 2, 4, s // 4, INK)
    cv.fill_rect(x + s // 8, y + s * 3 // 4, s * 3 // 4, 4, INK)
    cv.fill_rect(cx - 2, y + s // 12, 4, s // 6, INK)


def icon_pentagon(cv, x, y, s):
    """Pentagon shape with $."""
    import math
    cx, cy = x + s // 2, y + s // 2
    pts = []
    for k in range(5):
        a = math.radians(-90 + k * 72)
        pts.append((cx + int(s * 0.42 * math.cos(a)),
                    cy + int(s * 0.42 * math.sin(a))))
    for k in range(5):
        cv.line(pts[k][0], pts[k][1], pts[(k + 1) % 5][0], pts[(k + 1) % 5][1], INK)
    cv.text(cx - 9, cy - 7, '$', 2, RED)


def icon_chart(cv, x, y, s):
    """Falling chart line (yen)."""
    cv.vline(x + 6, y + 6, s - 12, INK, 2)
    cv.hline(x + 6, y + s - 6, s - 12, INK, 2)
    pts = [(x + 8, y + s // 4), (x + s // 3, y + s // 3),
           (x + s // 2, y + s // 2), (x + s * 2 // 3, y + s * 2 // 3),
           (x + s - 8, y + s - 10)]
    for k in range(len(pts) - 1):
        cv.line(pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1], RED)
    cv.text(x + s // 3, y + 2, 'YEN', 1, INK)


def icon_satellite(cv, x, y, s):
    """Satellite with panels."""
    cx, cy = x + s // 2, y + s // 2
    cv.fill_rect(x + 4, cy - 6, s // 4, 12, BLUE)
    cv.fill_rect(x + s * 3 // 4 - 4, cy - 6, s // 4, 12, BLUE)
    cv.fill_rect(cx - 8, cy - 8, 16, 16, INK)
    cv.line(cx - 8, cy - 8, x + s // 4, cy - 6, INK)
    cv.line(cx + 8, cy - 8, x + s * 3 // 4, cy - 6, INK)
    cv.circle(cx + 12, cy - 12, 3, RED)
    cv.line(cx + 10, cy - 10, cx + 18, cy - 18, RED)


def icon_chip(cv, x, y, s):
    """AI chip."""
    cv.rect(x + s // 4, y + s // 4, s // 2, s // 2, INK, 3)
    cv.fill_rect(x + s // 3, y + s // 3, s // 3, s // 3, RED)
    for k in range(3):
        cv.hline(x + s // 6, y + s // 3 + k * s // 6, s // 6, INK, 2)
        cv.hline(x + s * 5 // 6 - s // 6, y + s // 3 + k * s // 6, s // 6, INK, 2)
        cv.vline(x + s // 3 + k * s // 6, y + s // 6, s // 6, INK, 2)
        cv.vline(x + s // 3 + k * s // 6, y + s * 5 // 6 - s // 6, s // 6, INK, 2)


# ------------------------------------------------------------- layout -------
M = 36                      # margin
CW = W - 2 * M              # content width = 952

LEAD = "BUFFETT"
LEAD2 = "DIES AT 96"


def draw(cv):
    # --- masthead ------------------------------------------------------
    cv.fill_rect(0, 20, W, 4, RED)
    cv.text_center(34, "THE WORLD IN ONE PAGE", 2, GREY)
    cv.text_center(62, "THURSDAY, 3 DECEMBER 2026", 4, INK)
    cv.text_center(106, "THE DAY'S WORLD NEWS - SUMMED UP IN ONE IMAGE", 2, GREY)
    cv.hline(M, 132, CW, INK, 2)
    cv.hline(M, 137, CW, INK, 1)

    # --- lead story: Buffett -------------------------------------------
    y = 152
    cv.text(M, y, "THE ORACLE OF OMAHA", 2, RED)
    cv.text(M, y + 30, LEAD, 7, INK)
    cv.text(M, y + 84, LEAD2, 7, RED)
    cv.para(M, y + 146,
            "BERKSHIRE HATHAWAY SAYS ITS CHAIRMAN EMERITUS PASSED AWAY "
            "PEACEFULLY ON 1 DECEMBER. HE BUILT A FAILING TEXTILE MILL INTO "
            "A $1.2 TRILLION EMPIRE AND BECAME THE WORLD'S MOST ADMIRED INVESTOR.",
            2, 620, INK)
    # portrait box, right of lead
    bx, by, bw, bh = 700, y, 288, 214
    cv.rect(bx, by, bw, bh, INK, 2)
    cv.fill_rect(bx + 2, by + 2, bw - 4, bh - 4, LIGHT)
    icon_bust(cv, bx + 74, by + 10, 140)
    cv.text_center(by + 158, "WARREN BUFFETT", 2, INK, cx=bx + bw // 2)
    cv.text_center(by + 176, "1930 - 2026", 2, RED, cx=bx + bw // 2)

    # --- two big cards: Kyiv / Beijing ---------------------------------
    y = 392
    card_h = 148
    for (cx0, cw, title, body, icon) in (
        (M, 464, "KYIV UNDER FIRE",
         "RUSSIAN MISSILES AND DRONES KILLED 24 PEOPLE ACROSS UKRAINE. "
         "DEBRIS DAMAGED THE GERMAN EMBASSY AND HIT THE BRITISH "
         "AMBASSADOR'S RESIDENCE IN KYIV.",
         icon_explosion),
        (M + 488, 464, "XI WELCOMES KIM",
         "NORTH KOREA'S LEADER WAS GREETED IN BEIJING, AS CHINA AND "
         "PYONGYANG SHOW A UNITED FRONT TO THE WORLD.",
         icon_flags),
    ):
        cv.fill_rect(cx0, y, cw, card_h, LIGHT)
        cv.rect(cx0, y, cw, card_h, INK, 2)
        cv.text(cx0 + 14, y + 12, title, 3, RED)
        icon(cv, cx0 + 14, y + 48, 84)
        cv.para(cx0 + 112, y + 50, body, 2, cw - 126, INK)

    # --- grid: six cards, 2 columns x 3 rows ---------------------------
    grid = [
        ("BOAT DISASTER OFF AFRICA",
         "A MIGRANT BOAT WITH ABOUT 300 ABOARD CAPSIZED OFF MAURITANIA. "
         "200+ FEARED DEAD.", icon_boat),
        ("EPSTEIN BILL GOES TO TRUMP",
         "THE US SENATE VOTED UNANIMOUSLY TO FORCE RELEASE OF MORE EPSTEIN "
         "RECORDS.", icon_capitol),
        ("TRUMP WANTS $1.5 TRILLION",
         "THE PRESIDENT URGED CONGRESS TO PASS A RECORD DEFENCE BUDGET, "
         "CITING CHINA'S BUILD-UP.", icon_pentagon),
        ("YEN BREAKS 160 TO THE DOLLAR",
         "JAPAN'S CURRENCY HIT ITS WEAKEST SINCE JULY. TOKYO WARNED OF "
         "BOLD ACTION.", icon_chart),
        ("SPACE ARMS RACE",
         "PENTAGON: CHINA TESTED A SPACE WEAPON. GERMANY ANSWERED WITH A "
         "6.7 BILLION EURO PACKAGE.",
         icon_satellite),
        ("NVIDIA CHIEF ON THE HILL",
         "THE NVIDIA CEO FACED CONGRESS AS ITS TOP AI CHIPS REACHED "
         "CHINESE FIRMS.", icon_chip),
    ]
    gy = 556
    gh = 84
    for i, (title, body, icon) in enumerate(grid):
        gx = M + (i % 2) * 488
        gyy = gy + (i // 2) * (gh + 16)
        cv.fill_rect(gx, gyy, 464, gh, WHITE)
        cv.rect(gx, gyy, 464, gh, INK, 1)
        icon(cv, gx + 8, gyy + 12, 60)
        cv.text(gx + 78, gyy + 8, title, 2, RED)
        cv.para(gx + 78, gyy + 30, body, 2, 464 - 92, INK, leading=16)

    # --- also today strip: five single-line items, full width -----------
    ay = 852
    cv.text(M, ay, "ALSO TODAY", 2, RED)
    cv.hline(M, ay + 22, CW, INK, 2)
    items = [
        "ISRAEL RAZES SETTLER OUTPOSTS - TROOPS DEMOLISHED SIX IN THE WEST BANK.",
        "UN PROBE ON LEBANON - REASONABLE GROUNDS ISRAEL MAY HAVE COMMITTED WAR CRIMES.",
        "CHESS: GUKESH DRAWS GAME 7 - SINDAROV STILL LEADS THE WORLD TITLE MATCH.",
        "DISABILITY DAY - 3 DECEMBER MARKS THE DAY FOR PERSONS WITH DISABILITIES.",
        "EPSTEIN ESTATE PAYS $35M - A US JUDGE APPROVED THE SETTLEMENT FOR VICTIMS.",
    ]
    for i, line in enumerate(items):
        cv.text(M, ay + 32 + i * 21, line, 2, INK)

    # --- footer ----------------------------------------------------------
    cv.hline(M, 990, CW, INK, 1)
    cv.text_center(998, "SOURCES: REUTERS - AP - BBC - CNN - BERKSHIRE HATHAWAY",
                   1, GREY)


# ------------------------------------------------------------- PNG write ----
def chunk(tag, data):
    c = tag + data
    return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)


def write_png(cv, path):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', ihdr)
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += chunk(b'IEND', b'')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    path = os.path.join(out_dir, 'entry.png')
    cv = Canvas(W, H, PAPER)
    draw(cv)
    n = write_png(cv, path)
    print(f"wrote {path} ({n} bytes)")


if __name__ == '__main__':
    main()
