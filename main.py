#!/usr/bin/env python3
"""news-image-20261203-v2: a magazine-cover summary of the world's news of
Thursday 3 December 2026, drawn with the Python 3.13 standard library only.

Concept (genuinely different from the v1 broadsheet): a bold magazine cover
on white paper. One dominant hero panel -- KIM IN BEIJING, the first state
visit, drawn as a red-and-gold cover with an armoured-train graphic -- then
eight numbered cover lines and a black "ALSO TODAY" ticker band.

The program writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png),
1024x1024, deterministic: two runs produce byte-identical PNGs.
No network, no fonts, no third-party libraries: a hand-defined 5x7 bitmap
font, a small rasterizer and a zlib PNG encoder, all written here.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
WHITE = (255, 255, 255)
BLACK = (18, 18, 18)
RED = (166, 25, 46)        # deep cover red
RED_BRIGHT = (200, 16, 46)
GOLD = (242, 183, 5)
GOLD_LIGHT = (255, 210, 63)
GREY = (110, 110, 110)
GREY_DARK = (70, 70, 70)
LIGHT = (238, 238, 238)

# ------------------------------------------------------------------- font
# 5x7 bitmap font, one 35-char string per glyph (7 rows of 5, '#' = on).
# Uppercase, digits and punctuation only: the whole cover is set in caps.
FONT = {
    "A": "01110100011000111111100011000110001",
    "B": "11110100011000111110100011000111110",
    "C": "01110100011000010000100001000101110",
    "D": "11110100011000110001100011000111110",
    "E": "11111100001000011110100001000011111",
    "F": "11111100001000011110100001000010000",
    "G": "01110100011000010111100011000101111",
    "H": "10001100011000111111100011000110001",
    "I": "01110001000010000100001000010001110",
    "J": "00111000100001000010000101001001100",
    "K": "10001100101010011000101001001010001",
    "L": "10000100001000010000100001000011111",
    "M": "10001110111010110101100011000110001",
    "N": "10001110011010110011100011000110001",
    "O": "01110100011000110001100011000101110",
    "P": "11110100011000111110100001000010000",
    "Q": "01110100011000110001101011001001101",
    "R": "11110100011000111110101001001010001",
    "S": "01111100001000001110000010000111110",
    "T": "11111001000010000100001000010000100",
    "U": "10001100011000110001100011000101110",
    "V": "10001100011000110001100010101000100",
    "W": "10001100011000110101101011101110001",
    "X": "10001100010101000100010101000110001",
    "Y": "10001100010101000100001000010000100",
    "Z": "11111000010001000100010001000011111",
    "0": "01110100011001110101110011000101110",
    "1": "00100011000010000100001000010001110",
    "2": "01110100010000100010001000100011111",
    "3": "11110000010000101110000010000111110",
    "4": "00010001100101010010111110001000010",
    "5": "11111100001111000001000011000101110",
    "6": "01110100001000011110100011000101110",
    "7": "11111000010001000100010001000010000",
    "8": "01110100011000101110100011000101110",
    "9": "01110100011000101111000010000101110",
    ".": "00000000000000000000000000110001100",
    ",": "00000000000000000000011000010001000",
    ":": "00000011000110000000011000110000000",
    ";": "00000011000110000000011000010001000",
    "'": "00100001000100000000000000000000000",
    "-": "00000000000000001110000000000000000",
    "(": "00010001000100001000010000010000010",
    ")": "01000001000001000010000100010001000",
    "&": "01100100101010001000101011001001101",
    "/": "00001000100001000100010001000100000",
    "%": "11001110100001000100010000101110011",
    "+": "00000001000010011111001000010000000",
    "!": "00100001000010000100001000000000100",
    "?": "01110100010000100010001000000000100",
    "$": "00100011111010001110001011111000100",
    '"': "01010010100101000000000000000000000",
    "=": "00000000001111100000111110000000000",
    "*": "00000101010111010101000000000000000",
    " ": "00000000000000000000000000000000000",
}


def text_width(text, scale):
    """Width in pixels of `text` at `scale` (6 units per char incl. gap)."""
    return len(text) * 6 * scale


# ----------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            row = bytes(color) * (x1 - x0)
            self.px[i:i + (x1 - x0) * 3] = row

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, thick=3):
        for t in range(thick):
            rr = r - t
            for yy in range(cy - rr, cy + rr + 1):
                dx = int((rr * rr - (yy - cy) ** 2) ** 0.5)
                self.set(cx - dx, yy, color)
                self.set(cx + dx, yy, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.rect(x0, y0, thick, thick, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def glyph(self, ch, x, y, scale, color, bold=False):
        bits = FONT.get(ch, FONT[" "])
        for row in range(7):
            for col in range(5):
                if bits[row * 5 + col] == "1":
                    self.rect(x + col * scale, y + row * scale,
                              scale, scale, color)
                    if bold:
                        self.rect(x + col * scale + 1, y + row * scale,
                                  scale, scale, color)

    def text(self, s, x, y, scale, color, bold=False):
        for ch in s:
            self.glyph(ch, x, y, scale, color, bold)
            x += 6 * scale
        return x

    def text_center(self, s, cx, y, scale, color, bold=False):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, color, bold)

    def wrap(self, s, max_chars):
        """Greedy word wrap to lines of at most max_chars characters."""
        words, lines, cur = s.split(" "), [], ""
        for word in words:
            nxt = (cur + " " + word).strip()
            if len(nxt) <= max_chars:
                cur = nxt
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h,
                                      8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------- the cover
def draw_hero_train(c, x0, y, x1):
    """Gold armoured train crossing the bottom of the hero panel."""
    # rails
    c.hline(x0, y + 52, x1 - x0, BLACK, 3)
    c.hline(x0, y + 60, x1 - x0, BLACK, 3)
    # sleepers
    for x in range(x0, x1, 34):
        c.rect(x, y + 50, 8, 16, BLACK)
    # body
    c.rect(x0, y, x1 - x0, 46, GOLD)
    c.rect(x0, y, x1 - x0, 8, GOLD_LIGHT)
    # roof line
    c.hline(x0, y + 8, x1 - x0, BLACK, 2)
    # windows: a row of black carriage windows
    wx = x0 + 26
    while wx + 34 < x1 - 20:
        c.rect(wx, y + 14, 34, 20, BLACK)
        wx += 52
    # wheels
    for wx in range(x0 + 60, x1 - 40, 120):
        c.disc(wx, y + 52, 11, BLACK)
        c.disc(wx, y + 52, 4, GOLD)
    # star on the nose
    c.rect(x1 - 30, y + 14, 20, 20, RED)
    c.text("*", x1 - 28, y + 12, 3, GOLD_LIGHT)


def draw_cover():
    c = Canvas(W, H, WHITE)
    # black print border
    c.rect(0, 0, W, 8, BLACK)
    c.rect(0, H - 8, W, 8, BLACK)
    c.rect(0, 0, 8, H, BLACK)
    c.rect(W - 8, 0, 8, H, BLACK)

    # ---- masthead ------------------------------------------------------
    c.text_center("THE DAY", W // 2, 26, 13, BLACK, bold=True)
    # thin rules flanking the masthead
    c.hline(48, 66, 150, RED, 4)
    c.hline(W - 48 - 150, 66, 150, RED, 4)
    c.text_center("THE WORLD IN ONE PICTURE", W // 2, 124, 2, GREY_DARK)

    # ---- date band -----------------------------------------------------
    c.rect(24, 152, W - 48, 40, RED)
    c.text_center("THURSDAY 3 DECEMBER 2026", W // 2, 162, 3, WHITE,
                  bold=True)

    # ---- hero panel: KIM IN BEIJING ------------------------------------
    hx0, hy0, hx1, hy1 = 24, 206, 1000, 644
    c.rect(hx0, hy0, hx1 - hx0, hy1 - hy0, RED)
    # gold sun, top right
    c.disc(884, 268, 52, GOLD)
    c.ring(884, 268, 62, GOLD, 3)
    # kicker
    c.text("THE SUMMIT", hx0 + 24, hy0 + 20, 3, GOLD_LIGHT, bold=True)
    # headline
    c.text("KIM IN", hx0 + 24, hy0 + 46, 14, WHITE, bold=True)
    c.text("BEIJING", hx0 + 24, hy0 + 152, 14, WHITE, bold=True)
    # subheads
    c.text("FIRST STATE VISIT TO CHINA", hx0 + 24, hy0 + 266, 4,
           GOLD_LIGHT, bold=True)
    c.text("XI AND KIM PLEDGE CLOSER TIES", hx0 + 24, hy0 + 298, 4,
           WHITE, bold=True)
    # dateline strip under the subheads
    c.hline(hx0 + 24, hy0 + 338, 560, GOLD, 3)
    c.text("ARRIVES BY ARMOURED TRAIN", hx0 + 24, hy0 + 348, 2, WHITE)
    # the two flags, filling the hero's right side
    fx, fy = 780, 356
    # China: red field, gold stars
    c.rect(fx, fy, 92, 56, RED_BRIGHT)
    c.rect(fx - 3, fy - 3, 98, 62, WHITE)  # border drawn first? no: redraw
    c.rect(fx, fy, 92, 56, RED_BRIGHT)
    c.disc(fx + 16, fy + 15, 7, GOLD)
    for sx, sy in ((36, 10), (42, 18), (38, 28), (28, 30)):
        c.disc(fx + sx, fy + sy, 3, GOLD)
    c.text("CHINA", fx + 16, fy + 62, 2, WHITE)
    # North Korea: blue-white-red-white-blue bands, white disc, red star
    nx = 884
    c.rect(nx - 3, fy - 3, 98, 62, WHITE)
    c.rect(nx, fy, 92, 56, (20, 60, 160))
    c.rect(nx, fy + 14, 92, 4, WHITE)
    c.rect(nx, fy + 18, 92, 20, RED_BRIGHT)
    c.rect(nx, fy + 38, 92, 4, WHITE)
    c.disc(nx + 24, fy + 28, 10, WHITE)
    c.text("*", nx + 19, fy + 21, 2, RED_BRIGHT)
    c.text("N. KOREA", nx + 6, fy + 62, 2, WHITE)
    # train along the bottom of the panel
    draw_hero_train(c, hx0 + 24, hy1 - 70, hx1 - 24)

    return c


# ------------------------------------------------------- cover lines + band
COVER_LINES = [
    # (number, headline, deck) -- left column first, then right
    ("01", "BUFFETT DIES AT 96", "THE ORACLE OF OMAHA, 1930-2026"),
    ("02", "CAINE DIES AT 93", "TWO-TIME OSCAR WINNER"),
    ("03", "EPSTEIN BILL PASSES", "SENATE SENDS IT TO TRUMP"),
    ("04", "GAZA CLINIC STRIKE", "TWO MSF STAFF KILLED"),
    ("05", "KYIV UNDER FIRE", "UK ENVOY HOME HIT; 6 DIE IN KHARKIV"),
    ("06", "CHINA SPACE WEAPON", "PENTAGON CONFIRMS OCTOBER TEST"),
    ("07", "AFTERSHOCKS IN ALASKA", "AFTER 7.4 AND 6.8 QUAKES"),
    ("08", "MYANMAR BUS CRASH", "AT LEAST 24 DEAD"),
]

TICKER = (
    "UN: ISRAEL COMMITTED WAR CRIMES IN LEBANON - IRAN USED STARLINK IN "
    "ATTACKS ON US FORCES - OPENAI COUNTERSUES APPLE - HASINA TO RETURN "
    "16 DEC - ABU DHABI GP FINALE - KING CHARLES CONDEMNS CHURCH ATTACKS "
    "- ZELENSKY VISITS THE FRONT"
)


def draw_cover_lines(c):
    c.text("THE REST OF THE DAY", 24, 664, 3, BLACK, bold=True)
    c.hline(24, 692, W - 48, RED, 4)
    col_x = (24, 524)
    for i, (num, head, deck) in enumerate(COVER_LINES):
        x = col_x[i // 4]
        y = 706 + (i % 4) * 50
        c.text(num, x, y, 3, RED, bold=True)
        c.text(head, x + 54, y, 3, BLACK, bold=True)
        c.text(deck, x + 54, y + 25, 2, GREY_DARK)


def draw_bottom_band(c):
    c.rect(24, 908, W - 48, 108, BLACK)
    c.text("ALSO TODAY", 48, 920, 3, GOLD, bold=True)
    lines = c.wrap(TICKER, 77)
    y = 948
    for line in lines:
        c.text(line, 48, y, 2, WHITE)
        y += 17
    c.text("SOURCES: AP, REUTERS, AFP, BBC, NYT, WASHINGTON POST, USGS",
           48, 996, 2, (175, 175, 175))


def draw():
    c = draw_cover()
    draw_cover_lines(c)
    draw_bottom_band(c)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(draw(), path)
    print(f"wrote {path} ({size} bytes)")


if __name__ == "__main__":
    main()
