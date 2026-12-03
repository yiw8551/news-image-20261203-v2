#!/usr/bin/env python3
"""news-image-20261203 v2 — "The Day in One Page".

Renders a 1024x1024 broadsheet front page summing up Thursday 3 December 2026.
Pure standard library. Draws with a hand-built stroke font and flat vector scenes,
then writes the PNG bytes directly (zlib + struct). No PIL, no network, no fonts
from disk. Deterministic: same input -> same bytes.
"""
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette ---
PAPER   = (244, 235, 216)   # warm newsprint beige
PAPER2  = (238, 226, 200)   # slightly deeper beige
INK     = (26, 26, 26)      # near-black
RED     = (178, 38, 30)     # headline red
NAVY    = (31, 58, 95)      # numbers strip
NAVY2   = (46, 90, 136)     # lighter navy
GOLD    = (201, 162, 39)
GRAY    = (107, 98, 87)     # muted caption gray
LINE    = (120, 108, 88)    # hairline
WHITE   = (255, 253, 246)
SKY     = (146, 178, 205)
SKY_D   = (58, 74, 110)
ORANGE  = (214, 116, 44)
GREEN   = (74, 124, 78)
TEAL    = (42, 110, 110)

# ------------------------------------------------------------- stroke font --
# Glyphs on a 5 x 7 grid (x 0..5, y 0..7), each a list of polylines.
# All-caps newspaper style; lowercase is uppercased before drawing.
FONT = {
'A': [[(0, 7), (2.5, 0), (5, 7)], [(1.3, 4.4), (3.7, 4.4)]],
'B': [[(0, 0), (0, 7)], [(0, 0), (3.2, 0), (4.4, 1.2), (4.4, 2.4), (3.2, 3.5), (0, 3.5)],
      [(0, 3.5), (3.4, 3.5), (4.6, 4.8), (4.6, 5.8), (3.4, 7), (0, 7)]],
'C': [[(4.6, 1.2), (3.4, 0), (1.4, 0), (0, 1.4), (0, 5.6), (1.4, 7), (3.4, 7), (4.6, 5.8)]],
'D': [[(0, 0), (0, 7), (2.8, 7), (4.6, 5.4), (4.6, 1.6), (2.8, 0), (0, 0)]],
'E': [[(4.2, 0), (0, 0), (0, 7), (4.2, 7)], [(0, 3.5), (3.2, 3.5)]],
'F': [[(4.2, 0), (0, 0), (0, 7)], [(0, 3.5), (3.2, 3.5)]],
'G': [[(4.6, 1.2), (3.4, 0), (1.4, 0), (0, 1.4), (0, 5.6), (1.4, 7), (3.4, 7),
       (4.6, 5.8), (4.6, 3.6), (2.4, 3.6)]],
'H': [[(0, 0), (0, 7)], [(5, 0), (5, 7)], [(0, 3.5), (5, 3.5)]],
'I': [[(1, 0), (4, 0)], [(2.5, 0), (2.5, 7)], [(1, 7), (4, 7)]],
'J': [[(2.8, 0), (5, 0), (5, 5.4), (3.8, 7), (1.8, 7), (0.6, 5.6)]],
'K': [[(0, 0), (0, 7)], [(4.6, 0), (0.8, 3.6)], [(2.2, 4.4), (4.6, 7)]],
'L': [[(0, 0), (0, 7), (4.4, 7)]],
'M': [[(0, 7), (0, 0), (2.5, 4), (5, 0), (5, 7)]],
'N': [[(0, 7), (0, 0), (5, 7), (5, 0)]],
'O': [[(1.4, 0), (3.6, 0), (5, 1.4), (5, 5.6), (3.6, 7), (1.4, 7), (0, 5.6), (0, 1.4), (1.4, 0)]],
'P': [[(0, 0), (0, 7)], [(0, 0), (3.4, 0), (4.6, 1.2), (4.6, 2.6), (3.4, 3.6), (0, 3.6)]],
'Q': [[(1.4, 0), (3.6, 0), (5, 1.4), (5, 5.6), (3.6, 7), (1.4, 7), (0, 5.6), (0, 1.4), (1.4, 0)],
      [(3.4, 5.2), (5, 7)]],
'R': [[(0, 0), (0, 7)], [(0, 0), (3.4, 0), (4.6, 1.2), (4.6, 2.6), (3.4, 3.6), (0, 3.6)],
      [(2.2, 3.6), (4.8, 7)]],
'S': [[(4.4, 1.2), (3.2, 0), (1.6, 0), (0.4, 1.2), (0.4, 2.6), (1.6, 3.5), (3.4, 3.5),
       (4.6, 4.4), (4.6, 5.8), (3.4, 7), (1.6, 7), (0.4, 5.8)]],
'T': [[(0, 0), (5, 0)], [(2.5, 0), (2.5, 7)]],
'U': [[(0, 0), (0, 5.6), (1.4, 7), (3.6, 7), (5, 5.6), (5, 0)]],
'V': [[(0, 0), (2.5, 7), (5, 0)]],
'W': [[(0, 0), (1.2, 7), (2.5, 3.5), (3.8, 7), (5, 0)]],
'X': [[(0, 0), (5, 7)], [(5, 0), (0, 7)]],
'Y': [[(0, 0), (2.5, 3.4), (5, 0)], [(2.5, 3.4), (2.5, 7)]],
'Z': [[(0, 0), (5, 0), (0, 7), (5, 7)]],
'0': [[(1.4, 0), (3.6, 0), (5, 1.4), (5, 5.6), (3.6, 7), (1.4, 7), (0, 5.6), (0, 1.4), (1.4, 0)]],
'1': [[(1.6, 1), (2.8, 0), (2.8, 7)], [(1, 7), (4.4, 7)]],
'2': [[(0.6, 1.6), (1.6, 0), (3.6, 0), (4.6, 1.4), (4.6, 2.6), (0.4, 7), (4.8, 7)]],
'3': [[(0.6, 0.8), (2, 0), (3.6, 0), (4.6, 1.2), (4.6, 2.6), (3.4, 3.5), (4.6, 4.4),
       (4.6, 5.8), (3.6, 7), (2, 7), (0.6, 6.2)]],
'4': [[(0.4, 5), (3.6, 0), (3.6, 7)], [(0, 5), (4.8, 5)]],
'5': [[(4.6, 0), (0.4, 0), (0.4, 3.4), (3.2, 3.4), (4.6, 4.6), (4.6, 5.8), (3.4, 7), (1.4, 7), (0.4, 6)]],
'6': [[(4.4, 1), (3, 0), (1.4, 0), (0.2, 1.6), (0.2, 5.4), (1.4, 7), (3.2, 7),
       (4.6, 5.6), (4.6, 4), (3.2, 3.2), (1, 3.2)]],
'7': [[(0, 0), (5, 0), (2.2, 7)]],
'8': [[(1.4, 0), (3.6, 0), (4.8, 1.2), (4.8, 2.6), (3.6, 3.5), (1.4, 3.5), (0.2, 2.6),
       (0.2, 1.2), (1.4, 0)],
      [(1.4, 3.5), (3.6, 3.5), (4.8, 4.6), (4.8, 5.8), (3.6, 7), (1.4, 7), (0.2, 5.8),
       (0.2, 4.6), (1.4, 3.5)]],
'9': [[(0.6, 6), (2, 7), (3.6, 7), (4.8, 5.4), (4.8, 1.6), (3.6, 0), (1.8, 0),
       (0.4, 1.4), (0.4, 3), (1.8, 3.8), (4, 3.8)]],
'.': [[(2.1, 6.2), (2.9, 6.2)]],
',': [[(2.1, 6.2), (2.9, 6.2)], [(2.7, 6.6), (1.8, 7.6)]],
':': [[(2.1, 1.6), (2.9, 1.6)], [(2.1, 5.2), (2.9, 5.2)]],
';': [[(2.1, 1.6), (2.9, 1.6)], [(2.1, 5.2), (2.9, 5.2)], [(2.7, 5.6), (1.8, 7.4)]],
'!': [[(2.5, 0), (2.5, 4.6)], [(2.1, 6.2), (2.9, 6.2)]],
'?': [[(0.8, 1.8), (1.8, 0), (3.4, 0), (4.4, 1), (4.4, 2.2), (2.6, 3.4), (2.6, 4.6)],
      [(2.1, 6.2), (2.9, 6.2)]],
"'": [[(2.6, 0), (2.2, 1.8)]],
'"': [[(1.6, 0), (1.2, 1.8)], [(3.6, 0), (3.2, 1.8)]],
'-': [[(0.6, 3.6), (4.4, 3.6)]],
'(': [[(3.6, 0), (2, 1.4), (2, 5.6), (3.6, 7)]],
')': [[(1.4, 0), (3, 1.4), (3, 5.6), (1.4, 7)]],
'/': [[(4.2, 7), (0.8, 0)]],
'%': [[(4.4, 7), (0.6, 0)],
      [(0.8, 1.2), (1.8, 1.2), (1.8, 2.4), (0.8, 2.4), (0.8, 1.2)],
      [(3.2, 4.6), (4.2, 4.6), (4.2, 5.8), (3.2, 5.8), (3.2, 4.6)]],
'+': [[(2.5, 0.8), (2.5, 6.2)], [(0.6, 3.5), (4.4, 3.5)]],
'=': [[(0.6, 2.4), (4.4, 2.4)], [(0.6, 4.6), (4.4, 4.6)]],
'*': [[(2.5, 0.6), (2.5, 6.4)], [(0.4, 2), (4.6, 5)], [(4.6, 2), (0.4, 5)]],
'°': [[(1.4, 0.4), (3.2, 0.4), (3.8, 1.2), (3.8, 2.2), (3.2, 3), (1.4, 3), (0.8, 2.2), (0.8, 1.2), (1.4, 0.4)]],
'·': [[(2.1, 3.2), (2.9, 3.2)]],
'$': [[(4.2, 1.2), (3, 0), (1.8, 0), (0.6, 1.2), (0.6, 2.6), (1.8, 3.5), (3.2, 3.5),
       (4.4, 4.4), (4.4, 5.8), (3.2, 7), (1.8, 7), (0.6, 5.8)], [(2.5, 0), (2.5, 7)]],
'#': [[(1.8, 0), (1.4, 7)], [(3.4, 0), (3, 7)], [(0.2, 2.4), (4.8, 2.4)], [(0.2, 4.6), (4.8, 4.6)]],
'[': [[(3.6, 0), (1.2, 0), (1.2, 7), (3.6, 7)]],
']': [[(1.4, 0), (3.8, 0), (3.8, 7), (1.4, 7)]],
'_': [[(0.4, 7), (4.6, 7)]],
'<': [[(4, 0.6), (1, 3.5), (4, 6.4)]],
'>': [[(1, 0.6), (4, 3.5), (1, 6.4)]],
}
ADV = 6.0  # advance width in grid units (5 + 1 spacing)


# ------------------------------------------------------------------ canvas --
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg) * (w * h)
        self.clip = (0, 0, w, h)

    def set_clip(self, x, y, w, h):
        self.clip = (int(x), int(y), int(x + w), int(y + h))

    def clear_clip(self):
        self.clip = (0, 0, self.w, self.h)

    def _set(self, x, y, c):
        cx0, cy0, cx1, cy1 = self.clip
        if cx0 <= x < cx1 and cy0 <= y < cy1 and 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, int(x)), max(0, int(y))
        x1, y1 = min(self.w, int(x + w)), min(self.h, int(y + h))
        cx0, cy0, cx1, cy1 = self.clip
        x0, y0 = max(x0, cx0), max(y0, cy0)
        x1, y1 = min(x1, cx1), min(y1, cy1)
        for yy in range(y0, y1):
            base = yy * self.w * 3
            for xx in range(x0, x1):
                i = base + xx * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x0, x1, y, c, t=1):
        for yy in range(int(y), int(y) + t):
            for xx in range(int(x0), int(x1)):
                self._set(xx, yy, c)

    def vline(self, x, y0, y1, c, t=1):
        for xx in range(int(x), int(x) + t):
            for yy in range(int(y0), int(y1)):
                self._set(xx, yy, c)

    def disc(self, cx, cy, r, c):
        r = int(r)
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r + r:
                    self._set(int(cx) + dx, int(cy) + dy, c)

    def circle(self, cx, cy, r, c, fill=True):
        r = int(r)
        if fill:
            self.disc(cx, cy, r, c)
        else:
            for a in range(360):
                import math
                x = cx + r * math.cos(math.radians(a))
                y = cy + r * math.sin(math.radians(a))
                self._set(int(x), int(y), c)

    def line(self, x0, y0, x1, y1, c, t=1):
        """Thick line: stamp discs along a Bresenham walk."""
        x0, y0, x1, y1 = float(x0), float(y0), float(x1), float(y1)
        dx, dy = x1 - x0, y1 - y0
        steps = int(max(abs(dx), abs(dy))) + 1
        r = max(0, (t - 1) // 2)
        for i in range(steps + 1):
            f = i / steps if steps else 0
            x = x0 + dx * f
            y = y0 + dy * f
            if r <= 0:
                self._set(int(round(x)), int(round(y)), c)
            else:
                self.disc(x, y, r, c)

    def poly(self, pts, c):
        """Scanline fill of a polygon (pts = list of (x, y))."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y0, y1 = int(max(0, min(ys))), int(min(self.h - 1, max(ys)))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x0, y0p = pts[i]
                x1, y1p = pts[(i + 1) % n]
                if (y0p <= y < y1p) or (y1p <= y < y0p):
                    t = (y - y0p) / (y1p - y0p)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa, xb = int(xs[k]), int(xs[k + 1])
                for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                    self._set(x, y, c)

    def ring(self, cx, cy, r, c, t=2):
        import math
        for a in range(720):
            th = math.radians(a * 0.5)
            x = cx + r * math.cos(th)
            y = cy + r * math.sin(th)
            self.disc(x, y, max(1, t // 2), c)

    # ------------------------------------------------------------- text -----
    def text(self, x, y, s, c, txt, weight=1.0, align="left", track=0.0):
        """Draw text with the stroke font. s = px per grid unit.
        (x, y) is the top-left of the first glyph cell (for left align)."""
        txt = txt.upper()
        lw = max(1, int(round(s * 0.62 * weight)))
        if align != "left":
            wdt = self.text_w(s, txt, track)
            if align == "center":
                x = x - wdt / 2
            elif align == "right":
                x = x - wdt
        cx = float(x)
        for ch in txt:
            if ch == " ":
                cx += ADV * s + track
                continue
            glyph = FONT.get(ch)
            if glyph is None:
                cx += ADV * s + track
                continue
            for stroke in glyph:
                for (ax, ay), (bx, by) in zip(stroke, stroke[1:]):
                    self.line(cx + ax * s, y + ay * s, cx + bx * s, y + by * s, c, lw)
            cx += ADV * s + track
        return cx

    def text_w(self, s, txt, track=0.0):
        txt = txt.upper()
        return len(txt) * ADV * s + max(0, len(txt) - 1) * track

    def wrap(self, txt, s, maxw, track=0.0):
        """Greedy word wrap; returns list of lines (uppercased)."""
        words = txt.upper().split(" ")
        lines, cur = [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.text_w(s, trial, track) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def png_bytes(cv):
    """Encode the canvas as a PNG (filter 0 rows, zlib level 9)."""
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ------------------------------------------------------------------ scenes --
# Each scene draws a flat hand-drawn-style illustration into (x, y, w, h).
# All scenes are vector shapes only — no photographs.

def scene_kyiv(cv, x, y, w, h):
    # Dusk sky over Kyiv: dark blue to ember horizon, skyline, opera dome, smoke.
    cv.rect(x, y, w, h, SKY_D)
    cv.rect(x, y + h * 0.55, w, h * 0.45, (196, 96, 52))
    cv.rect(x, y + h * 0.72, w, h * 0.28, (74, 52, 66))
    # skyline silhouettes
    sil = (30, 30, 46)
    bw = w / 9
    heights = [0.42, 0.30, 0.52, 0.36, 0.60, 0.34, 0.46, 0.30, 0.40]
    for i, hh in enumerate(heights):
        bx = x + i * bw
        cv.rect(bx + 2, y + h - h * hh - 6, bw - 4, h * hh, sil)
    # opera house dome
    dx, dy = x + w * 0.5, y + h * 0.78
    cv.poly([(dx - 40, dy), (dx - 40, dy - 20), (dx - 24, dy - 20), (dx - 24, dy)], (52, 52, 60))
    cv.circle(dx, dy - 20, 22, (232, 214, 170))
    cv.rect(dx - 2, dy - 46, 4, 8, GOLD)
    for wx0 in (-30, -12, 6, 24):
        cv.rect(dx + wx0, dy - 14, 6, 12, (90, 80, 60))
    # smoke columns
    for sx, sh in ((0.16, 0.42), (0.78, 0.52), (0.62, 0.34)):
        px = x + w * sx
        cv.poly([(px - 8, y + h * 0.62), (px - 14, y + h * (0.62 - sh)),
                 (px + 6, y + h * (0.62 - sh)), (px + 12, y + h * 0.62)], (120, 116, 112))
        cv.disc(px - 4, y + h * (0.62 - sh), 9, (140, 136, 130))
    # drones as small crosses in the sky
    for dx2, dy2 in ((0.24, 0.16), (0.68, 0.10), (0.86, 0.24)):
        px, py = x + w * dx2, y + h * dy2
        cv.line(px - 6, py, px + 6, py, INK, 2)
        cv.line(px, py - 3, px, py + 3, INK, 2)
    # ember glow line
    cv.rect(x, y + h - 8, w, 3, ORANGE)


def scene_buffett(cv, x, y, w, h):
    # Tribute: rising candlesticks, Berkshire "B", Omaha skyline at dusk.
    cv.rect(x, y, w, h, (233, 224, 196))
    cv.rect(x, y + h * 0.72, w, h * 0.28, (196, 182, 148))
    # skyline
    for i, hh in enumerate([0.16, 0.22, 0.13, 0.26, 0.18]):
        bx = x + i * (w / 5)
        cv.rect(bx + 3, y + h * 0.72 - h * hh, w / 5 - 6, h * hh, (96, 86, 66))
    # candlesticks rising left to right
    vals = [0.20, 0.28, 0.24, 0.38, 0.34, 0.50, 0.46, 0.62, 0.58, 0.74]
    cw = w / len(vals)
    for i, v in enumerate(vals):
        cx0 = x + i * cw + cw * 0.22
        top = y + h * 0.66 - h * v * 0.75
        cv.rect(cx0, top, cw * 0.56, h * v * 0.75, GREEN if i % 2 == 0 else (52, 96, 62))
        cv.vline(cx0 + cw * 0.28, top - 6, top + h * v * 0.75 + 6, INK, 1)
    # trend arrow
    cv.line(x + w * 0.06, y + h * 0.60, x + w * 0.94, y + h * 0.10, RED, 3)
    cv.line(x + w * 0.94, y + h * 0.10, x + w * 0.86, y + h * 0.10, RED, 3)
    cv.line(x + w * 0.94, y + h * 0.10, x + w * 0.94, y + h * 0.18, RED, 3)
    # Berkshire B medallion
    mx, my = x + w * 0.82, y + h * 0.30
    cv.circle(mx, my, 26, NAVY)
    cv.ring(mx, my, 26, GOLD, 2)
    cv.text(mx, my - 13, 3.4, GOLD, "B", weight=1.4, align="center")


def scene_gaza(cv, x, y, w, h):
    # Rain over a tent camp: grey sky, slanted rain, white tents, flood water.
    cv.rect(x, y, w, h, (158, 168, 178))
    cv.rect(x, y + h * 0.62, w, h * 0.38, (96, 118, 138))
    # clouds
    for cx0, cy0 in ((0.18, 0.10), (0.55, 0.06), (0.82, 0.14)):
        cv.disc(x + w * cx0, y + h * cy0, 22, (120, 130, 140))
        cv.disc(x + w * cx0 + 20, y + h * cy0 + 4, 16, (120, 130, 140))
    # rain
    for i in range(26):
        rx = x + (i * 37) % int(w)
        ry = y + (i * 53) % int(h * 0.6)
        cv.line(rx, ry, rx - 7, ry + 16, (226, 232, 238), 1)
    # tents
    tents = [(0.06, 0.86), (0.30, 0.95), (0.56, 0.82), (0.78, 0.94)]
    for tx, ts in tents:
        bx, by = x + w * tx, y + h * 0.78
        s = w * 0.11 * ts
        cv.poly([(bx - s, by), (bx, by - s * 0.85), (bx + s, by)], (238, 234, 222))
        cv.line(bx, by - s * 0.85, bx, by, (150, 140, 120), 2)
        cv.line(bx - s, by, bx + s, by, (150, 140, 120), 2)
    # flood puddles
    for px, pw in ((0.14, 0.20), (0.48, 0.26), (0.80, 0.18)):
        cv.disc(x + w * px, y + h * 0.90, pw * w * 0.5, (58, 96, 140))
        cv.disc(x + w * px, y + h * 0.90, pw * w * 0.32, (110, 150, 190))


def scene_clipper(cv, x, y, w, h):
    # Europa Clipper slingshots past Earth: black sky, stars, Earth arc, craft.
    cv.rect(x, y, w, h, (12, 14, 26))
    for i in range(40):
        sx = x + (i * 53 + 11) % int(w)
        sy = y + (i * 29 + 7) % int(h)
        cv.disc(sx, sy, 1, WHITE)
    # Earth arc bottom-left
    cv.circle(x + w * 0.10, y + h * 1.28, int(h * 0.62), (46, 110, 178))
    cv.circle(x + w * 0.10, y + h * 1.28, int(h * 0.55), (120, 178, 120))
    cv.circle(x + w * 0.10, y + h * 1.28, int(h * 0.50), (46, 110, 178))
    # trajectory arc
    import math
    for a in range(0, 90, 2):
        th = math.radians(a)
        px = x + w * 0.18 + math.cos(th) * w * 0.55
        py = y + h * 0.85 - math.sin(th) * h * 0.62
        cv.disc(px, py, 1, GOLD)
    # spacecraft: gold body + two solar wings
    cx0, cy0 = x + w * 0.62, y + h * 0.34
    cv.line(cx0 - 62, cy0 + 10, cx0 - 12, cy0 + 2, (40, 90, 160), 7)
    cv.line(cx0 + 12, cy0 - 2, cx0 + 62, cy0 - 10, (40, 90, 160), 7)
    cv.rect(cx0 - 12, cy0 - 8, 24, 16, GOLD)
    cv.rect(cx0 - 6, cy0 - 12, 12, 5, (220, 220, 220))
    cv.disc(cx0 - 62, cy0 + 10, 3, ORANGE)
    cv.disc(cx0 + 62, cy0 - 10, 3, ORANGE)


def scene_estonia(cv, x, y, w, h):
    # Estonian flag stripes + closed border gate at Narva.
    cv.rect(x, y, w, h * 0.34, (0, 114, 206))
    cv.rect(x, y + h * 0.34, w, h * 0.33, INK)
    cv.rect(x, y + h * 0.67, w, h * 0.33, WHITE)
    # pine silhouettes
    for tx in (0.08, 0.86):
        px = x + w * tx
        cv.poly([(px - 12, y + h * 0.98), (px, y + h * 0.72), (px + 12, y + h * 0.98)], (30, 70, 40))
        cv.rect(px - 2, y + h * 0.96, 4, 8, (60, 40, 20))
    # gate posts + striped barrier arm
    cv.rect(x + w * 0.14, y + h * 0.42, 8, h * 0.56, (60, 60, 60))
    cv.rect(x + w * 0.82, y + h * 0.42, 8, h * 0.56, (60, 60, 60))
    for i in range(7):
        fx = x + w * (0.16 + i * 0.10)
        cv.poly([(fx, y + h * 0.44), (fx + w * 0.05, y + h * 0.44),
                 (fx + w * 0.05, y + h * 0.52), (fx, y + h * 0.52)],
                RED if i % 2 == 0 else WHITE)
    # CLOSED sign
    sx, sy = x + w * 0.30, y + h * 0.58
    cv.rect(sx, sy, w * 0.40, h * 0.22, RED)
    cv.rect(sx + 2, sy + 2, w * 0.40 - 4, h * 0.22 - 4, WHITE)
    cv.text(sx + w * 0.20, sy + h * 0.055, 1.9, RED, "CLOSED", weight=1.3, align="center")


def scene_spain(cv, x, y, w, h):
    # Spanish flag stripes + ballot box + parliament columns.
    cv.rect(x, y, w, h * 0.26, (198, 40, 40))
    cv.rect(x, y + h * 0.26, w, h * 0.48, (252, 196, 0))
    cv.rect(x, y + h * 0.74, w, h * 0.26, (198, 40, 40))
    # parliament columns
    for i in range(5):
        cx0 = x + w * (0.10 + i * 0.20)
        cv.rect(cx0, y + h * 0.52, 10, h * 0.40, WHITE)
        cv.rect(cx0 - 3, y + h * 0.48, 16, 6, WHITE)
    cv.rect(x + w * 0.06, y + h * 0.42, w * 0.88, 8, WHITE)
    # ballot box
    bx, by = x + w * 0.62, y + h * 0.66
    cv.rect(bx, by, w * 0.30, h * 0.26, (250, 248, 240))
    cv.rect(bx, by, w * 0.30, 5, RED)
    cv.line(bx + w * 0.10, by - 16, bx + w * 0.20, by - 2, RED, 4)
    cv.line(bx + w * 0.10, by - 16, bx + w * 0.05, by - 2, RED, 4)


def scene_gukesh(cv, x, y, w, h):
    # Chessboard, white king vs black queen, clock showing 15:00.
    cv.rect(x, y, w, h, (232, 222, 196))
    bs = min(w, h) * 0.62
    bx, by = x + (w - bs) / 2, y + (h - bs) / 2
    sq = bs / 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                cv.rect(bx + c * sq, by + r * sq, sq, sq, (60, 48, 38))
    # white king (left) and black queen (right)
    kx, ky = bx + sq * 0.8, by + sq * 2.0
    cv.poly([(kx - 12, ky + 16), (kx - 8, ky - 8), (kx - 4, ky - 2), (kx, ky - 14),
             (kx + 4, ky - 2), (kx + 8, ky - 8), (kx + 12, ky + 16)], WHITE)
    cv.line(kx, ky - 20, kx, ky - 12, WHITE, 3)
    cv.line(kx - 5, ky - 16, kx + 5, ky - 16, WHITE, 3)
    qx, qy = bx + sq * 3.1, by + sq * 2.0
    cv.poly([(qx - 12, qy + 16), (qx - 9, qy - 6), (qx - 4, qy - 12), (qx, qy - 4),
             (qx + 4, qy - 12), (qx + 9, qy - 6), (qx + 12, qy + 16)], INK)
    # clock chip
    cv.rect(x + w - 52, y + 6, 46, 18, NAVY)
    cv.text(x + w - 29, y + 9, 1.5, WHITE, "15:00", weight=1.2, align="center")


def scene_eisenkot(cv, x, y, w, h):
    # Knesset + seat bar: 48 of 120.
    cv.rect(x, y, w, h, (214, 206, 182))
    # Knesset building
    cv.rect(x + w * 0.16, y + h * 0.42, w * 0.68, h * 0.34, (250, 248, 240))
    for i in range(6):
        cx0 = x + w * (0.20 + i * 0.115)
        cv.rect(cx0, y + h * 0.48, 7, h * 0.28, (190, 184, 168))
    cv.poly([(x + w * 0.30, y + h * 0.42), (x + w * 0.50, y + h * 0.20),
             (x + w * 0.70, y + h * 0.42)], (120, 130, 150))
    cv.rect(x + w * 0.14, y + h * 0.76, w * 0.72, 5, (120, 130, 150))
    # seat bar: 48 blue of 120
    bx, by, bw2 = x + w * 0.08, y + h * 0.86, w * 0.84
    cv.rect(bx, by, bw2, 9, (200, 196, 186))
    cv.rect(bx, by, bw2 * 48 / 120, 9, NAVY2)
    cv.vline(bx + bw2 * 61 / 120, by - 2, by + 11, RED, 2)
    cv.text(bx + bw2 * 0.5, by - 16, 1.8, INK, "48 / 120", weight=1.3, align="center")


def scene_riyadh(cv, x, y, w, h):
    # Night over Riyadh: Faisaliah globe tower, intercept burst, falling debris.
    cv.rect(x, y, w, h, (18, 22, 44))
    for i in range(24):
        sx = x + (i * 47 + 13) % int(w)
        sy = y + (i * 31 + 5) % int(h * 0.5)
        cv.disc(sx, sy, 1, WHITE)
    # city lights
    for i in range(9):
        bx = x + i * (w / 9) + 4
        cv.rect(bx, y + h * 0.86, w / 9 - 8, h * 0.14, (40, 40, 60))
        cv.disc(bx + 8, y + h * 0.88, 1, GOLD)
    # Faisaliah tower with globe
    tx = x + w * 0.68
    cv.poly([(tx - 16, y + h), (tx - 8, y + h * 0.18), (tx + 8, y + h * 0.18),
             (tx + 16, y + h)], (90, 100, 130))
    cv.circle(tx, y + h * 0.24, 20, (150, 180, 210))
    cv.ring(tx, y + h * 0.24, 20, GOLD, 2)
    # intercept burst
    bx2, by2 = x + w * 0.26, y + h * 0.30
    for ang in range(0, 360, 30):
        import math
        th = math.radians(ang)
        cv.line(bx2, by2, bx2 + 22 * math.cos(th), by2 + 22 * math.sin(th), ORANGE, 2)
    cv.disc(bx2, by2, 8, (255, 200, 90))
    # falling debris dots
    for dx2, dy2 in ((0.34, 0.52), (0.40, 0.62), (0.30, 0.66)):
        cv.disc(x + w * dx2, y + h * dy2, 2, ORANGE)


def scene_haiti(cv, x, y, w, h):
    # Island of Hispaniola, houses, sun.
    cv.rect(x, y, w, h, (150, 190, 220))
    cv.circle(x + w * 0.84, y + h * 0.16, 14, (255, 214, 90))
    # island shape
    cv.poly([(x + w * 0.06, y + h * 0.62), (x + w * 0.22, y + h * 0.44),
             (x + w * 0.48, y + h * 0.40), (x + w * 0.74, y + h * 0.50),
             (x + w * 0.94, y + h * 0.58), (x + w * 0.86, y + h * 0.72),
             (x + w * 0.60, y + h * 0.82), (x + w * 0.30, y + h * 0.80),
             (x + w * 0.10, y + h * 0.72)], (116, 160, 96))
    cv.poly([(x + w * 0.30, y + h * 0.80), (x + w * 0.60, y + h * 0.82),
             (x + w * 0.86, y + h * 0.72), (x + w * 0.74, y + h * 0.66),
             (x + w * 0.40, y + h * 0.68)], (210, 196, 150))
    # houses
    for hx, hy in ((0.24, 0.56), (0.44, 0.52), (0.62, 0.58)):
        px, py = x + w * hx, y + h * hy
        cv.rect(px, py, 14, 10, WHITE)
        cv.poly([(px - 2, py), (px + 7, py - 8), (px + 16, py)], RED)
    # waves
    for wy in (0.88, 0.94):
        for wx0 in range(0, int(w), 26):
            cv.line(x + wx0, y + h * wy, x + wx0 + 12, y + h * wy, (240, 244, 248), 2)


def scene_climate(cv, x, y, w, h):
    # Globe + rising red thermometer.
    cv.rect(x, y, w, h, (226, 232, 236))
    gx, gy = x + w * 0.34, y + h * 0.52
    cv.circle(gx, gy, int(h * 0.34), (70, 130, 190))
    cv.poly([(gx - 22, gy - 6), (gx - 8, gy - 20), (gx + 4, gy - 8), (gx + 18, gy - 14),
             (gx + 12, gy + 4), (gx - 2, gy + 10), (gx - 16, gy + 12)], (90, 170, 100))
    cv.poly([(gx - 18, gy + 16), (gx - 4, gy + 12), (gx + 8, gy + 20), (gx - 10, gy + 24)], (90, 170, 100))
    # heat waves
    for wx0 in (0.62, 0.72, 0.82):
        px = x + w * wx0
        for k in range(5):
            yy = y + h * (0.20 + k * 0.13)
            cv.line(px - 5, yy, px + 5, yy - 6, RED, 2)
    # thermometer
    tx = x + w * 0.88
    cv.rect(tx - 4, y + h * 0.18, 8, h * 0.56, WHITE)
    cv.rect(tx - 4, y + h * 0.18, 8, 3, INK)
    cv.rect(tx - 2, y + h * 0.30, 4, h * 0.44, RED)
    cv.circle(tx, y + h * 0.76, 9, RED)


def scene_famine(cv, x, y, w, h):
    # Cracked dry earth, empty bowl, drooping wheat.
    cv.rect(x, y, w, h, (238, 222, 180))
    cv.circle(x + w * 0.80, y + h * 0.18, 16, (240, 200, 110))
    cv.rect(x, y + h * 0.66, w, h * 0.34, (198, 168, 118))
    # cracks
    for (cx0, cy0, cx1, cy1) in ((0.12, 0.68, 0.30, 0.86), (0.30, 0.86, 0.44, 0.70),
                                 (0.58, 0.68, 0.72, 0.88), (0.72, 0.88, 0.88, 0.74),
                                 (0.44, 0.70, 0.58, 0.68)):
        cv.line(x + w * cx0, y + h * cy0, x + w * cx1, y + h * cy1, (120, 92, 52), 2)
    # empty bowl
    bx, by = x + w * 0.42, y + h * 0.62
    cv.poly([(bx - 34, by - 12), (bx + 34, by - 12), (bx + 22, by + 14), (bx - 22, by + 14)], (90, 70, 60))
    cv.rect(bx - 34, by - 16, 68, 5, (60, 48, 40))
    # drooping wheat stalk
    cv.line(x + w * 0.82, y + h * 0.66, x + w * 0.74, y + h * 0.34, (150, 128, 60), 3)
    for k in range(4):
        gx = x + w * (0.76 - k * 0.012)
        gy = y + h * (0.40 + k * 0.06)
        cv.line(gx, gy, gx - 8, gy - 4, (190, 164, 80), 2)
        cv.line(gx, gy, gx + 8, gy - 4, (190, 164, 80), 2)


def scene_pope(cv, x, y, w, h):
    # Church with cross, small flame at the door, candle of peace.
    cv.rect(x, y, w, h, (226, 214, 186))
    cv.circle(x + w * 0.78, y + h * 0.20, 15, (240, 205, 120))
    # church body + tower
    cv.rect(x + w * 0.18, y + h * 0.48, w * 0.56, h * 0.44, (250, 246, 236))
    cv.poly([(x + w * 0.14, y + h * 0.48), (x + w * 0.46, y + h * 0.26),
             (x + w * 0.78, y + h * 0.48)], (178, 52, 44))
    cv.rect(x + w * 0.68, y + h * 0.30, w * 0.12, h * 0.62, (250, 246, 236))
    cv.poly([(x + w * 0.66, y + h * 0.30), (x + w * 0.74, y + h * 0.16),
             (x + w * 0.82, y + h * 0.30)], (178, 52, 44))
    # cross on tower
    cx0, cy0 = x + w * 0.74, y + h * 0.08
    cv.line(cx0, cy0, cx0, cy0 + 12, GOLD, 3)
    cv.line(cx0 - 5, cy0 + 4, cx0 + 5, cy0 + 4, GOLD, 3)
    # arched door + flame
    dx0, dy0 = x + w * 0.40, y + h * 0.92
    cv.poly([(dx0 - 10, dy0), (dx0 - 10, dy0 - 22), (dx0, dy0 - 30), (dx0 + 10, dy0 - 22),
             (dx0 + 10, dy0)], (60, 44, 36))
    cv.poly([(dx0 - 4, dy0), (dx0 - 7, dy0 - 10), (dx0, dy0 - 18), (dx0 + 7, dy0 - 10),
             (dx0 + 4, dy0)], ORANGE)
    cv.disc(dx0, dy0 - 8, 3, (255, 210, 90))
    # round window
    cv.circle(x + w * 0.46, y + h * 0.56, 7, SKY)
    cv.ring(x + w * 0.46, y + h * 0.56, 7, INK, 1)


# ------------------------------------------------------------------ layout --
def chip(cv, x, y, txt, fg, bg, s=1.35):
    wdt = cv.text_w(s, txt) + 10
    cv.rect(x, y, wdt, 13, bg)
    cv.text(x + 5, y + 2, s, fg, txt, weight=1.2)
    return wdt

BADGE_BG = {"CONFIRMED": NAVY, "REPORTED": ORANGE, "OFFICIAL": GREEN, "TODAY": RED}


def big_card(cv, x, y, w, h, scene, tag, badge, headline, deck, source):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, INK)  # placeholder border drawn over below
    cv.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
    cv.set_clip(x + 1, y + 1, w - 2, 140)
    scene(cv, x + 1, y + 1, w - 2, 140)
    cv.clear_clip()
    ty = y + 148
    cv.text(x + 8, ty, 1.6, RED, tag, weight=1.3)
    bw = cv.text_w(1.35, badge) + 10
    cv.rect(x + w - 8 - bw, ty - 2, bw, 14, BADGE_BG[badge])
    cv.text(x + w - 8 - bw + 5, ty, 1.35, WHITE, badge, weight=1.2)
    hy = y + 168
    lines = cv.wrap(headline, 2.5, w - 16)
    for ln in lines[:2]:
        cv.text(x + 8, hy, 2.5, INK, ln, weight=1.25)
        hy += 21
    dy = hy + 6
    for ln in cv.wrap(deck, 1.55, w - 16)[:4]:
        cv.text(x + 8, dy, 1.55, (58, 54, 48), ln)
        dy += 13
    cv.text(x + 8, y + h - 14, 1.3, GRAY, source)


def small_card(cv, x, y, w, h, scene, tag, headline, source):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
    cv.set_clip(x + 1, y + 1, w - 2, 46)
    scene(cv, x + 1, y + 1, w - 2, 46)
    cv.clear_clip()
    cv.text(x + 6, y + 49, 1.25, RED, tag, weight=1.3)
    hy = y + 61
    for ln in cv.wrap(headline, 1.7, w - 12)[:2]:
        cv.text(x + 6, hy, 1.7, INK, ln, weight=1.2)
        hy += 13
    cv.text(x + 6, y + h - 9, 1.15, GRAY, source)


BIG = [
    (scene_kyiv, "UKRAINE · OVERNIGHT", "CONFIRMED", "KYIV COUNTS 24 DEAD",
     "STRIKES KILL 24 ACROSS UKRAINE, 10 IN KYIV. A DRONE HITS THE GERMAN "
     "EMBASSY BY THE OPERA HOUSE. 2 DEC.",
     "REUTERS · BBC · ZMINA"),
    (scene_buffett, "TRIBUTE · 1 DEC", "CONFIRMED", "THE ORACLE 1930-2026",
     "WARREN BUFFETT DIES AT 96. BERKSHIRE: HE 'PASSED AWAY PEACEFULLY'. "
     "ABEL TOOK THE HELM IN JANUARY.",
     "BERKSHIRE HATHAWAY · REUTERS · AP"),
    (scene_gaza, "GAZA · 2 DEC", "CONFIRMED", "TENTS UNDER WATER",
     "SECOND STORM IN A MONTH FLOODS 20,000+ TENTS. RAIN SWAMPS HOSPITAL "
     "WARDS; 1.5M PEOPLE LIVE IN CAMPS.",
     "REUTERS · SAVE THE CHILDREN"),
]

SMALL = [
    (scene_riyadh, "MIDDLE EAST · 01:59", "MISSILE DEBRIS OVER RIYADH",
     "SAUDI DEFENCE · CONFIRMED"),
    (scene_estonia, "EUROPE · 30 NOV", "ESTONIA SEALS ITS BORDER",
     "ERR · AP · OFFICIAL"),
    (scene_spain, "EUROPE · 29 NOV", "SPAIN TURNS RIGHT",
     "REUTERS · PP 132, VOX 52"),
    (scene_eisenkot, "ISRAEL · SUN 6 DEC", "EISENKOT: 48 SEATS, 3 DAYS LEFT",
     "REUTERS · REPORTED"),
    (scene_haiti, "CARIBBEAN · 1 DEC", "HAITI: RECORD 1.5M DISPLACED",
     "UN NEWS · OFFICIAL"),
    (scene_climate, "CLIMATE · 2 DEC", "NOVEMBER: FIRST MONTH OVER 2C",
     "COPERNICUS · AP · OFFICIAL"),
    (scene_famine, "HORN OF AFRICA · 2 DEC", "FAMINE LIGHTS FLASH RED",
     "UN · OFFICIAL"),
    (scene_pope, "VATICAN · 2 DEC", "POPE: 'RACIST' CHURCH ATTACKS",
     "AP · REUTERS · CONFIRMED"),
    (scene_gukesh, "CHESS · TODAY 15:00 CET", "GUKESH'S LAST STAND, GAME 8",
     "CHESS.COM · TODAY"),
    (scene_clipper, "SPACE · 20:14 UTC", "CLIPPER SWINGS BY EARTH",
     "NASA · TODAY"),
]

BRIEFS = [
    "KIM WRAPS FIRST STATE VISIT TO CHINA",
    "MAURITANIA BOAT TOLL PUT AT 224",
    "EU BOARDS SHADOW-FLEET TANKER SOUFIA 1",
    "HOUSE PASSES 2ND EPSTEIN FILES BILL 419-4",
    "DELIMITATION BILL PASSES 363-166",
    "GERMANY PLANS EUR 6.7BN SPACE DEFENCE",
    "NVIDIA CHIEF GRILLED OVER CHINA CHIPS",
    "ISRAEL DEMOLISHES SIX SETTLER OUTPOSTS",
    "SENEGAL ASKS TIKTOK TO CUT BOAT VIDEOS",
    "RUSSIA: UKRAINE USED ALBANIAN COAST",
    "NOBEL PEACE BODY CHIEF DENIED NEW TERM",
    "HEZBOLLAH BACKERS PROTEST IN BEIRUT",
    "TRUMP CLEARS SYRIA FOR US MILITARY AID",
    "UAE QUITS SUDAN PEACE GROUP",
    "RUBIO WARNS OF 'UNIMAGINABLE' SPILLOVER",
    "UN: ISRAEL MAY HAVE COMMITTED WAR CRIMES",
    "WAPO: IRAN USED STARLINK IN US ATTACKS",
    "FORT HOOD EXECUTION CLEARED, HALTED",
    "JFK OPENS $4.2BN TERMINAL 6",
    "PARENTS SUE GOOGLE OVER GEMINI IN SCHOOLS",
    "CALIFORNIA STORM FLOODS, 1 DEAD",
    "TWO TEXAS MOSQUE FIRES INVESTIGATED",
    "FIRE INJURES 7 DEPORTED MIGRANTS IN CAR",
    "DUTCH PM: ASML CURBS 'EXTREMELY UNWISE'",
    "UK SUMMONS CHINA ENVOY OVER STUN BATON",
    "TAIWAN: CHEN HELD OVER ALLEGED CCP CASH",
    "TRUMP URGES $1.5TN DEFENCE BUDGET",
    "TRIBUNAL REJECTS FALKLANDS OIL CHALLENGE",
    "NZ GAS WARNING: $2BN, 10,000 JOBS AT RISK",
    "OPENAI SOLVES UK'S 'HARDEST' CYBER TEST",
    "CALIFORNIA SUES KALSHI OVER SPORTS BETS",
    "SUPREME COURT WEIGHS AR-15 BANS",
    "US SOLDIER IN MADURO-BET CASE TO TRIAL",
    "POPE LEO WEIGHS DAVOS MAIN-SPEAKER ROLE",
    "PENTAGON: CHINA TESTED A SPACE WEAPON",
    "NASA: KELVIN WAVES LIFT CALIFORNIA SEAS",
    "US PROPOSES ULTRA-PROCESSED FOOD RULES",
    "OIL RISES 3RD DAY; BRENT $95.53",
    "FED DECIDES WED 9 DEC; HIKE PRICED IN",
]

NUMBERS = [
    ("24", "KYIV DEAD, 2 DEC"),
    ("224", "MAURITANIA BOAT DEAD"),
    ("419-4", "EPSTEIN BILL VOTE"),
    ("2.05C", "NOVEMBER, FIRST MONTH"),
    ("1.5M", "HAITI DISPLACED"),
    ("$95.53", "BRENT, 3RD DAY UP"),
]

# Stylised wide world map, normalised 0..1000 x 0..100 y.
CONTINENTS = [
    [(60, 18), (110, 8), (170, 10), (210, 20), (225, 30), (200, 38), (185, 52),
     (160, 60), (140, 72), (120, 66), (95, 55), (70, 44), (55, 30)],          # N America
    [(235, 4), (255, 2), (268, 10), (250, 16), (238, 12)],                    # Greenland
    [(185, 62), (210, 58), (235, 64), (250, 76), (238, 96), (222, 98),
     (205, 84), (188, 72)],                                                    # S America
    [(470, 12), (505, 8), (530, 16), (520, 26), (495, 30), (478, 24), (465, 18)],  # Europe
    [(455, 44), (520, 38), (555, 46), (560, 62), (540, 84), (515, 92),
     (495, 78), (478, 60), (460, 50)],                                         # Africa
    [(540, 8), (640, 6), (720, 12), (790, 10), (860, 18), (900, 28), (880, 44),
     (830, 52), (790, 44), (760, 56), (720, 50), (680, 58), (640, 48),
     (600, 52), (565, 44), (545, 28)],                                         # Asia
    [(800, 74), (850, 70), (880, 78), (860, 90), (820, 90), (795, 82)],       # Australia
    [(462, 20), (470, 18), (472, 26), (464, 28)],                             # Britain
    [(880, 30), (895, 24), (905, 34), (892, 44)],                             # Japan
]
DOTS = [  # (nx, ny, label or None, label dx, label dy)
    (545, 20, "KYIV", 8, -4), (520, 12, None, 0, 0), (470, 26, "MADRID", -52, -4),
    (495, 20, None, 0, 0), (590, 46, "RIYADH", 8, -4), (575, 42, "GAZA", -8, 10),
    (448, 52, None, 0, 0), (625, 50, None, 0, 0), (705, 46, "DELHI", 8, -4),
    (805, 28, None, 0, 0), (168, 60, None, 0, 0), (135, 34, "OMAHA", 8, -4),
    (180, 38, None, 0, 0), (470, 16, None, 0, 0),
]


def draw_map(cv, x0, y0, w, h):
    cv.rect(x0, y0, w, h, (233, 226, 204))
    cv.text(x0 + 8, y0 + 5, 1.4, RED, "WHERE IT HAPPENED", weight=1.3)
    mx0, my0 = x0, y0 + 20
    mw, mh = w, h - 20
    # graticule
    for gx in range(125, 1000, 125):
        cv.vline(mx0 + gx / 1000 * mw, my0, my0 + mh, (205, 196, 170), 1)
    for gy in (25, 50, 75):
        cv.hline(mx0, mx0 + mw, my0 + gy / 100 * mh, (205, 196, 170), 1)
    # continents
    for poly in CONTINENTS:
        pts = [(mx0 + px / 1000 * mw, my0 + py / 100 * mh) for px, py in poly]
        cv.poly(pts, (196, 186, 158))
    # red dots
    for dx, dy, lab, ldx, ldy in DOTS:
        px = mx0 + dx / 1000 * mw
        py = my0 + dy / 100 * mh
        cv.disc(px, py, 4, RED)
        cv.ring(px, py, 5, WHITE, 1)
        if lab:
            cv.text(px + ldx, py + ldy, 1.1, INK, lab, weight=1.2)


def build():
    cv = Canvas(W, H, PAPER)
    # ---- masthead ----
    cv.rect(0, 0, W, 4, RED)
    cv.text(W / 2, 10, 1.55, RED, "THE WORLD IN ONE DAY · MAKE.FUN NEWS IMAGE",
            weight=1.2, align="center")
    cv.text(W / 2, 26, 5.0, INK, "THURSDAY 3 DECEMBER 2026", weight=1.15, align="center")
    cv.text(W / 2, 66, 1.5, GRAY, "52 STORIES · 13 REGIONS · 14 SCENES · FROM 01:59 TO 20:14 UTC",
            align="center")
    cv.hline(7, W - 7, 82, INK, 1)
    # ---- numbers strip ----
    cv.rect(0, 84, W, 36, NAVY)
    cw = W / 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx = cw * i + cw / 2
        cv.text(cx, 88, 2.6, WHITE, num, weight=1.3, align="center")
        cv.text(cx, 108, 1.25, GOLD, lab, align="center")
        if i:
            cv.vline(cw * i, 88, 116, (70, 95, 130), 1)
    # ---- big cards ----
    for i, (scene, tag, badge, head, deck, src) in enumerate(BIG):
        big_card(cv, 7 + i * 338, 124, 332, 266, scene, tag, badge, head, deck, src)
    # ---- small cards, two rows of five ----
    for r in range(2):
        for c in range(5):
            scene, tag, head, src = SMALL[r * 5 + c]
            small_card(cv, 7 + c * 204, 394 + r * 100, 198, 96, scene, tag, head, src)
    # ---- map ----
    draw_map(cv, 7, 594, 1010, 104)
    # ---- briefs ----
    cv.text(7, 704, 1.8, RED, "AND ALSO — THE REST OF THE DAY", weight=1.3)
    cv.text(W - 7, 704, 1.8, GRAY, "39 MORE STORIES", align="right")
    cv.hline(7, W - 7, 722, INK, 1)
    for idx, item in enumerate(BRIEFS):
        col = idx // 13
        row = idx % 13
        bx = 7 + col * 344
        by = 728 + row * 16
        cv.text(bx, by, 1.25, RED, "%d." % (idx + 1), weight=1.2)
        cv.text(bx + 22, by, 1.25, INK, item)
    # ---- date check ----
    cv.rect(7, 940, 4, 32, RED)
    cv.text(18, 943, 1.45, INK,
            "DATE CHECK: BUFFETT DIED 1 DEC · ESTONIA CLOSED 30 NOV · SPAIN VOTED 29 NOV",
            weight=1.1)
    cv.text(18, 958, 1.45, INK,
            "KYIV STRIKES 2 DEC, TOLL CONFIRMED 3 DEC · KIM VISIT 1-2 DEC, KCNA 3 DEC · SOUFIA BOARDING 1 DEC, AP 3 DEC",
            weight=1.1)
    # ---- footer ----
    cv.hline(7, W - 7, 978, INK, 1)
    cv.text(W / 2, 984, 1.5, INK, "ALL SCENES ARE HAND-DRAWN ILLUSTRATIONS, NOT PHOTOGRAPHS.",
            weight=1.2, align="center")
    cv.text(W / 2, 1000, 1.3, GRAY,
            "SOURCES: REUTERS · AP · BBC · UN NEWS · NASA · BERKSHIRE HATHAWAY · CHESS.COM · COMPILED 3 DEC 2026",
            align="center")
    return cv


if __name__ == "__main__":
    import hashlib
    import sys

    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    data = png_bytes(build())
    with open(out, "wb") as f:
        f.write(data)
    print("wrote %s %d bytes sha256=%s" % (out, len(data), hashlib.sha256(data).hexdigest()))
