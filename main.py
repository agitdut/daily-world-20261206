#!/usr/bin/env python3
"""Daily World - 6 December 2026: the day's world news in one image.

A pure-stdlib program. It draws a one-page newspaper front page for
Sunday 6 December 2026 onto a 1024x1024 canvas and writes it as a PNG
to $MAKEFUN_OUTPUT_DIR/entry.png (default /output). No network, no
randomness, no timestamps: two runs write byte-identical files.

Stories (all first reported on 6 December 2026, verified against
multiple news sources on the day):
  1. Pakistan: gunmen kill 8 hostages at the Reko Diq mine in
     Balochistan; all 7 attackers killed. Dead include 1 Australian
     and 2 South African workers.
  2. United States: Fort Hood killer Nidal Hasan executed by firing
     squad in Texas after the Supreme Court rejected final appeals.
  3. China: 26 killed in a truck fire inside an expressway tunnel
     in Fujian province.
  4. United States: Trump names UN ambassador Mike Waltz as White
     House press secretary from 1 January.
  5. Ukraine: MI6 chief says more than 600,000 Russian troops have
     been killed in the war.
  6. Gaza: heavy rain floods tent camps; aid groups warn of cold
     and disease for 1.4 million displaced people.
  7. Sport: Isack Hadjar takes a maiden F1 pole in Abu Dhabi;
     Brentford hold Manchester City 1-1.
"""

import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
INK = (18, 18, 18)
RED = (178, 28, 28)
BLUE = (28, 58, 96)
GREY = (110, 108, 100)
LIGHT = (232, 226, 210)
SLATE = (52, 68, 88)
ORANGE = (214, 96, 24)
YELLOW = (232, 178, 32)
WHITE = (255, 255, 255)
GREEN = (34, 110, 66)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells, '#' = ink, '.' = empty.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
}

# Em dash renders as a full-width bar.
FONT["—"] = ("00000", "00000", "00000", "11111", "00000", "00000", "00000")
# Bullet.
FONT["•"] = ("00000", "00000", "01100", "01100", "01100", "00000", "00000")


def text_width(text, scale):
    """Pixel width of text at the given scale (1px gap per glyph)."""
    return len(text) * 6 * scale - scale


def wrap_text(text, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for w in words:
            if not cur:
                cur = w
            elif len(cur) + 1 + len(w) <= max_chars:
                cur += " " + w
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x, y, length, color, thick=1):
        self.fill_rect(x, y, length, thick, color)

    def vline(self, x, y, length, color, thick=1):
        self.fill_rect(x, y, thick, length, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            if thick <= 1:
                self.set(x0, y0, color)
            else:
                self.fill_rect(x0 - thick // 2, y0 - thick // 2, thick, thick, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) * (yy - cy)) ** 0.5)
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def circle(self, cx, cy, r, color, thick=1):
        steps = max(24, 8 * r)
        import math
        prev = None
        for i in range(steps + 1):
            a = 2 * math.pi * i / steps
            p = (cx + int(r * math.cos(a)), cy + int(r * math.sin(a)))
            if prev is not None:
                self.line(prev[0], prev[1], p[0], p[1], color, thick)
            prev = p

    def fill_triangle(self, x0, y0, x1, y1, x2, y2, color):
        ys = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = ys
        if ay == cy:
            return
        for y in range(ay, cy + 1):
            if y < by:
                t1 = (y - ay) / (by - ay) if by != ay else 0
                xa = ax + (bx - ax) * t1
            else:
                t1 = (y - by) / (cy - by) if cy != by else 0
                xa = bx + (cx - bx) * t1
            t2 = (y - ay) / (cy - ay)
            xb = ax + (cx - ax) * t2
            lo, hi = sorted((int(xa), int(xb)))
            self.fill_rect(lo, y, hi - lo + 1, 1, color)

    def draw_char(self, ch, x, y, scale, color):
        glyph = FONT.get(ch.upper(), FONT["?"])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    self.fill_rect(x + col * scale, y + row * scale, scale, scale, color)

    def draw_text(self, text, x, y, scale, color, align="left"):
        if align == "center":
            x -= text_width(text, scale) // 2
        elif align == "right":
            x -= text_width(text, scale)
        for ch in text:
            self.draw_char(ch, x, y, scale, color)
            x += 6 * scale
        return x

    def draw_lines(self, lines, x, y, scale, color, gap=6, align="left"):
        for ln in lines:
            self.draw_text(ln, x, y, scale, color, align)
            y += 7 * scale + gap
        return y

    def draw_wrapped(self, text, x, y, width, scale, color, gap=5):
        max_chars = max(1, width // (6 * scale))
        lines = wrap_text(text, max_chars)
        return self.draw_lines(lines, x, y, scale, color, gap)


# -------------------------------------------------------------------- icons
def icon_mine(c, x, y, w, h):
    c.fill_rect(x, y, w, h, SLATE)
    c.fill_triangle(x + 8, y + h - 12, x + w // 3, y + 22, x + 2 * w // 3 - 20, y + h - 12, (120, 130, 145))
    c.fill_triangle(x + w // 3 + 6, y + h - 12, x + 2 * w // 3 + 20, y + 34, x + w - 8, y + h - 12, (88, 98, 114))
    c.fill_circle(x + w - 42, y + 30, 12, YELLOW)
    # location pin
    c.fill_circle(x + w // 2, y + h // 2 - 6, 10, RED)
    c.fill_triangle(x + w // 2 - 10, y + h // 2 + 2, x + w // 2 + 10, y + h // 2 + 2, x + w // 2, y + h // 2 + 22, RED)
    c.fill_circle(x + w // 2, y + h // 2 - 6, 4, WHITE)


def icon_scales(c, x, y, w, h):
    c.fill_rect(x, y, w, h, BLUE)
    cx, cy = x + w // 2, y + h // 2
    c.vline(cx, cy - 26, 52, WHITE, 3)
    c.hline(cx - 34, cy - 26, 68, WHITE, 3)
    c.fill_rect(cx - 4, cy + 26, 8, 4, WHITE)
    for s in (-1, 1):
        px = cx + s * 34
        c.line(px, cy - 26, px, cy - 8, WHITE, 2)
        c.fill_triangle(px - 14, cy - 8, px + 14, cy - 8, px, cy + 10, YELLOW)
        c.line(px - 14, cy - 8, px + 14, cy - 8, YELLOW, 2)
    c.fill_circle(cx, cy - 30, 5, YELLOW)


def icon_tunnel(c, x, y, w, h):
    c.fill_rect(x, y, w, h, INK)
    cx = x + w // 2
    # tunnel mouth: dark arch on grey wall
    c.fill_rect(x + 10, y + 10, w - 20, h - 20, (70, 70, 74))
    c.fill_circle(cx, y + h - 22, 28, (10, 10, 12))
    c.fill_rect(cx - 28, y + h - 22, 56, 22, (10, 10, 12))
    # flame
    c.fill_triangle(cx - 14, y + h - 24, cx + 14, y + h - 24, cx, y + 18, ORANGE)
    c.fill_triangle(cx - 8, y + h - 24, cx + 8, y + h - 24, cx, y + 34, YELLOW)
    c.fill_circle(cx, y + h - 30, 6, YELLOW)


def icon_whitehouse(c, x, y, w, h):
    c.fill_rect(x, y, w, h, LIGHT)
    bx, by = x + 18, y + h - 52
    bw, bh = w - 36, 52
    c.fill_rect(bx, by, bw, bh, WHITE)
    c.line(bx - 4, by, bx + bw // 2, by - 18, INK, 2)
    c.line(bx + bw // 2, by - 18, bx + bw + 4, by, INK, 2)
    c.fill_triangle(bx, by, bx + bw, by, bx + bw // 2, by - 18, WHITE)
    for i in range(4):
        colx = bx + 10 + i * ((bw - 20) // 3)
        c.fill_rect(colx, by + 8, 6, bh - 8, GREY)
    c.fill_rect(bx, by + bh - 4, bw, 4, INK)
    # flag
    c.vline(x + w - 22, y + 12, 30, INK, 2)
    c.fill_rect(x + w - 20, y + 12, 16, 10, RED)


def icon_shield(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (58, 28, 28))
    cx, cy = x + w // 2, y + h // 2
    pts_top = [(cx - 30, cy - 26), (cx + 30, cy - 26)]
    c.fill_rect(cx - 30, cy - 26, 60, 34, YELLOW)
    c.fill_triangle(cx - 30, cy + 8, cx + 30, cy + 8, cx, cy + 34, YELLOW)
    c.fill_rect(cx - 24, cy - 20, 48, 28, (58, 28, 28))
    c.fill_triangle(cx - 24, cy + 8, cx + 24, cy + 8, cx, cy + 28, (58, 28, 28))
    # star
    c.fill_circle(cx, cy - 2, 9, WHITE)
    c.fill_circle(cx, cy - 2, 4, RED)


def icon_rain(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (38, 78, 96))
    cx = x + w // 2
    c.fill_circle(cx - 18, y + 22, 14, WHITE)
    c.fill_circle(cx + 6, y + 18, 16, WHITE)
    c.fill_circle(cx + 22, y + 26, 11, WHITE)
    c.fill_rect(cx - 32, y + 26, 64, 10, WHITE)
    for i, dx in enumerate((-28, -10, 8, 26)):
        c.line(cx + dx, y + 44, cx + dx - 5, y + 56, (170, 210, 235), 3)
    # tent below
    c.fill_triangle(cx - 30, y + h - 10, cx, y + h - 34, cx + 30, y + h - 10, YELLOW)
    c.fill_triangle(cx - 8, y + h - 10, cx, y + h - 24, cx + 8, y + h - 10, INK)


def icon_checker(c, x, y, w, h):
    for r in range(3):
        for col in range(6):
            colr = INK if (r + col) % 2 == 0 else WHITE
            c.fill_rect(x + col * (w // 6), y + r * (h // 3), w // 6, h // 3, colr)
    c.vline(x - 3, y, h, INK, 3)


# --------------------------------------------------------------------- png
def chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def write_png(c, path):
    raw = bytearray()
    for yy in range(c.h):
        raw.append(0)  # filter: none
        raw += c.px[yy * c.w * 3:(yy + 1) * c.w * 3]
    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------------- layout
MARGIN = 28
CW = W - 2 * MARGIN  # 968


def rule(c, y, thick=2):
    c.hline(MARGIN, y, CW, INK, thick)


def draw_page():
    c = Canvas(W, H, PAPER)

    # ---- masthead
    c.draw_text("THE WORLD TODAY", W // 2, 26, 6, INK, "center")
    rule(c, 78, 2)
    c.draw_text("SUNDAY, 6 DECEMBER 2026", W // 2, 90, 5, RED, "center")
    c.draw_text("THE DAY'S WORLD NEWS IN ONE PAGE", W // 2, 134, 2, GREY, "center")
    rule(c, 154, 3)
    rule(c, 159, 1)

    # ---- lead story: Pakistan mine attack
    y = 172
    c.draw_text("PAKISTAN  •  SECURITY", MARGIN, y, 2, RED)
    y = 196
    c.draw_text("GUNMEN KILL 8 HOSTAGES", W // 2, y, 6, INK, "center")
    c.draw_text("AT PAKISTAN MINE", W // 2, y + 48, 6, INK, "center")
    y = 300
    icon_mine(c, MARGIN, y, 300, 118)
    deck = ("SEVEN ATTACKERS SHOT DEAD AS TROOPS STORM THE REKO DIQ "
            "COPPER AND GOLD CAMP IN BALOCHISTAN. THE DEAD INCLUDE ONE "
            "AUSTRALIAN AND TWO SOUTH AFRICAN WORKERS.")
    c.draw_wrapped(deck, MARGIN + 320, y + 4, CW - 320, 2, INK, gap=6)

    # ---- row 2: two stories
    rule(c, 436, 2)
    col_w = (CW - 24) // 2
    x2 = MARGIN + col_w + 24

    # Fort Hood
    c.draw_text("UNITED STATES  •  JUSTICE", MARGIN, 450, 2, RED)
    icon_scales(c, MARGIN, 474, col_w, 84)
    c.draw_text("FORT HOOD KILLER EXECUTED", MARGIN, 574, 3, INK)
    c.draw_text("BY FIRING SQUAD", MARGIN, 602, 3, INK)
    deck2 = ("NIDAL HASAN, WHO SHOT DEAD 13 PEOPLE AT THE TEXAS BASE "
             "IN 2009, IS PUT TO DEATH AFTER THE SUPREME COURT REJECTS "
             "HIS FINAL APPEALS.")
    c.draw_wrapped(deck2, MARGIN, 646, col_w, 2, INK, gap=5)

    # China tunnel fire
    c.draw_text("CHINA  •  DISASTER", x2, 450, 2, RED)
    icon_tunnel(c, x2, 474, col_w, 84)
    c.draw_text("26 KILLED IN CHINA", x2, 574, 3, INK)
    c.draw_text("TUNNEL FIRE", x2, 602, 3, INK)
    deck3 = ("A TRUCK BLAZE TRAPS DRIVERS INSIDE AN EXPRESSWAY TUNNEL "
             "IN FUJIAN PROVINCE, STATE MEDIA REPORT.")
    c.draw_wrapped(deck3, x2, 646, col_w, 2, INK, gap=5)

    # ---- row 3: three stories
    rule(c, 726, 2)
    col3 = (CW - 48) // 3
    xs = [MARGIN, MARGIN + col3 + 24, MARGIN + 2 * (col3 + 24)]

    c.draw_text("UNITED STATES  •  POLITICS", xs[0], 740, 2, RED)
    icon_whitehouse(c, xs[0], 764, col3, 62)
    c.draw_text("TRUMP NAMES WALTZ", xs[0], 838, 3, INK)
    c.draw_text("PRESS SECRETARY", xs[0], 865, 3, INK)
    deck4 = ("UN AMBASSADOR MIKE WALTZ TAKES THE WHITE HOUSE PODIUM "
             "FROM 1 JANUARY.")
    c.draw_wrapped(deck4, xs[0], 898, col3, 2, INK, gap=5)

    c.draw_text("UKRAINE  •  WAR", xs[1], 740, 2, RED)
    icon_shield(c, xs[1], 764, col3, 62)
    c.draw_text("600,000 RUSSIAN", xs[1], 838, 3, INK)
    c.draw_text("TROOPS KILLED", xs[1], 865, 3, INK)
    deck5 = ("MI6 CHIEF PUTS MOSCOW'S DEAD ABOVE 600,000 AS THE WAR "
             "NEARS ITS FIFTH YEAR.")
    c.draw_wrapped(deck5, xs[1], 898, col3, 2, INK, gap=5)

    c.draw_text("GAZA  •  AID", xs[2], 740, 2, RED)
    icon_rain(c, xs[2], 764, col3, 62)
    c.draw_text("RAINS FLOOD GAZA", xs[2], 838, 3, INK)
    c.draw_text("TENT CAMPS", xs[2], 865, 3, INK)
    deck6 = ("AID GROUPS WARN OF COLD AND DISEASE FOR 1.4 MILLION "
             "DISPLACED PEOPLE.")
    c.draw_wrapped(deck6, xs[2], 898, col3, 2, INK, gap=5)

    # ---- sport strip
    rule(c, 972, 2)
    icon_checker(c, MARGIN, 984, 54, 27)
    c.draw_text("SPORT: HADJAR TAKES MAIDEN F1 POLE IN ABU DHABI",
                MARGIN + 68, 984, 2, INK)
    c.draw_text("BRENTFORD HOLD MANCHESTER CITY 1-1",
                MARGIN + 68, 1002, 2, INK)

    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    canvas = draw_page()
    size = write_png(canvas, path)
    print(f"wrote {path} ({size} bytes, {W}x{H})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
