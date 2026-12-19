#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

One bold frame, built for thumbnail size: a giant orange cat face fills the
picture, wide innocent eyes side-glancing, one paw raised pads-to-camera in
denial ("NOT ME!"), the other huge paw still planted on oversized keyboard
keys, while the glowing screen behind shows gibberish and a red
REPLY-ALL SENT! banner. Stdlib only, deterministic.
"""
import os, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)

def C(r, g, b): return (r, g, b)
INK    = C(24, 22, 38)
SCREEN = C(178, 240, 235)
SCREEN2= C(140, 222, 225)
RED    = C(225, 32, 48)
WHITE  = C(255, 255, 255)
ORANGE = C(245, 146, 32)
ORANGE_D = C(205, 102, 18)
CREAM  = C(255, 236, 205)
PINK   = C(255, 120, 150)
PINK_D = C(235, 80, 115)
KEY    = C(245, 245, 250)
KEY_D  = C(55, 58, 82)
YELLOW = C(255, 205, 30)
GREEN  = C(20, 140, 90)
TEAL_D = C(16, 90, 105)

def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(c)

def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, x0), min(W, x1)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + x0) * 3
        px[i:i+len(row)] = row

def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        if not (0 <= y < H): continue
        t = (y - cy) / ry
        dx = int(rx * (1 - t * t) ** 0.5) if abs(t) <= 1 else 0
        rect(cx - dx, y, cx + dx + 1, y + 1, c)

def ellipse_ring(cx, cy, rx, ry, thick, c):
    ellipse(cx, cy, rx, ry, c)
    # caller redraws interior; helper kept simple via outline below

def outline_ellipse(cx, cy, rx, ry, thick, c):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        if abs(t) > 1: continue
        dx = int(rx * (1 - t * t) ** 0.5)
        rect(cx - dx, y, cx - dx + thick, y + 1, c)
        rect(cx + dx - thick, y, cx + dx + 1, y + 1, c)
    for x in range(cx - rx, cx + rx + 1):
        t = (x - cx) / rx
        if abs(t) > 1: continue
        dy = int(ry * (1 - t * t) ** 0.5)
        rect(x, cy - dy, x + 1, cy - dy + thick, c)
        rect(x, cy + dy - thick, x + 1, cy + dy + 1, c)

def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]; x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(int(x1 + (y - y1) * (x2 - x1) / (y2 - y1)))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(nodes[i], y, nodes[i+1] + 1, y + 1, c)

def line(x1, y1, x2, y2, thick, c):
    steps = max(abs(x2 - x1), abs(y2 - y1), 1)
    r = thick // 2
    for s in range(steps + 1):
        x = x1 + (x2 - x1) * s // steps
        y = y1 + (y2 - y1) * s // steps
        ellipse(x, y, r, r, c)

def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0+r, y0+r), (x1-r-1, y0+r), (x0+r, y1-r-1), (x1-r-1, y1-r-1)):
        ellipse(cx, cy, r, r, c)

# 5x7 block font
FONT = {
'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",
'C':"01110 10001 10000 10000 10000 10001 01110",'D':"11100 10010 10001 10001 10001 10010 11100",
'E':"11111 10000 10000 11110 10000 10000 11111",'F':"11111 10000 10000 11110 10000 10000 10000",
'G':"01110 10001 10000 10111 10001 10001 01111",'H':"10001 10001 10001 11111 10001 10001 10001",
'I':"01110 00100 00100 00100 00100 00100 01110",'J':"00111 00010 00010 00010 00010 10010 01100",
'K':"10001 10010 10100 11000 10100 10010 10001",'L':"10000 10000 10000 10000 10000 10000 11111",
'M':"10001 11011 10101 10101 10001 10001 10001",'N':"10001 11001 10101 10011 10001 10001 10001",
'O':"01110 10001 10001 10001 10001 10001 01110",'P':"11110 10001 10001 11110 10000 10000 10000",
'Q':"01110 10001 10001 10001 10101 10010 01101",'R':"11110 10001 10001 11110 10100 10010 10001",
'S':"01111 10000 10000 01110 00001 00001 11110",'T':"11111 00100 00100 00100 00100 00100 00100",
'U':"10001 10001 10001 10001 10001 10001 01110",'V':"10001 10001 10001 10001 10001 01010 00100",
'W':"10001 10001 10001 10101 10101 10101 01010",'X':"10001 01010 00100 00100 00100 01010 10001",
'Y':"10001 10001 01010 00100 00100 00100 00100",'Z':"11111 00001 00010 00100 01000 10000 11111",
'!':"00100 00100 00100 00100 00100 00000 00100",';':"00000 00110 00110 00000 00110 00100 01000",
'-':"00000 00000 00000 01110 00000 00000 00000",' ':"00000 00000 00000 00000 00000 00000 00000",
"'":"00100 00100 01000 00000 00000 00000 00000",
}
def text_w(s, scale): return len(s) * 6 * scale - scale
def text(x, y, s, scale, c):
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' ']).split()
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, c)
        x += 6 * scale
def text_c(cx, y, s, scale, c):
    text(cx - text_w(s, scale) // 2, y, s, scale, c)

def draw():
    # ---- glowing screen fills the frame ----
    rect(0, 0, W, H, INK)                       # monitor bezel
    rect(26, 26, W - 26, H - 26, SCREEN)
    rect(26, 26, W - 26, 330, SCREEN2)
    # red banner: the crime, already sent
    rect(26, 38, W - 26, 138, RED)
    text_c(512, 56, "REPLY-ALL SENT!", 9, WHITE)
    # huge gibberish the paw just typed, glowing on the screen
    text_c(512, 152, "ASDFGHJKL;", 9, TEAL_D)
    text(752, 238, "TYUI", 8, GREEN)
    text(752, 316, "ZXCV", 8, GREEN)

    # ---- giant cat head ----
    # ears
    poly([(220, 480), (326, 228), (478, 344)], INK)
    poly([(804, 480), (738, 238), (546, 344)], INK)
    poly([(244, 458), (334, 266), (456, 352)], ORANGE)
    poly([(780, 458), (724, 274), (568, 352)], ORANGE)
    poly([(288, 428), (344, 314), (408, 366)], PINK)
    poly([(742, 428), (708, 322), (616, 366)], PINK)
    # head with ink outline
    ellipse(512, 596, 362, 318, INK)
    ellipse(512, 596, 346, 302, ORANGE)
    # forehead stripes
    for x, y1, y2 in ((404, 316, 388), (512, 300, 380), (620, 316, 388)):
        line(x, y1, x, y2, 30, ORANGE_D)
    # cheek stripes
    line(196, 600, 286, 624, 24, ORANGE_D)
    line(828, 600, 738, 624, 24, ORANGE_D)
    # cream muzzle
    ellipse(512, 742, 212, 138, CREAM)
    # raised innocent brows
    line(282, 442, 356, 414, 24, INK); line(356, 414, 432, 424, 24, INK)
    line(742, 442, 668, 414, 24, INK); line(668, 414, 592, 424, 24, INK)
    # huge wide eyes, pupils side-glancing up-left (away from the banner)
    for cx in (356, 668):
        ellipse(cx, 540, 104, 122, INK)
        ellipse(cx, 540, 92, 110, WHITE)
        ellipse(cx - 34, 506, 46, 58, INK)          # pupil
        ellipse(cx - 52, 478, 17, 22, WHITE)        # highlight
        ellipse(cx - 14, 534, 9, 12, WHITE)
    # nose + tiny "o" mouth of denial
    poly([(468, 684), (556, 684), (512, 730)], PINK_D)
    outline_ellipse(512, 792, 40, 48, 16, INK)
    # whiskers, thick
    for y1, y2 in ((700, 672), (736, 736), (772, 800)):
        line(330, y1, 96, y2, 13, INK)
        line(694, y1, 928, y2, 13, INK)

    # ---- speech bubble: NOT ME! ----
    poly([(252, 382), (356, 452), (206, 462)], INK)
    poly([(258, 386), (338, 442), (222, 450)], WHITE)
    ellipse(192, 348, 188, 116, INK)
    ellipse(192, 348, 174, 102, WHITE)
    text_c(192, 276, "NOT", 10, INK)
    text_c(192, 358, "ME!", 10, RED)

    # ---- keyboard slab across the bottom ----
    rect(0, 838, W, H, INK)
    rect(0, 838, W, 860, KEY_D)
    keys = ["A", "S", "D", "F", "G", "H", "J", "K"]
    kw = 118
    for i, k in enumerate(keys):
        x = 14 + i * (kw + 8)
        pressed = (k == "J")
        rrect(x, 878, x + kw, 1006, 18, YELLOW if pressed else KEY)
        text_c(x + kw // 2, 912, k, 9, INK)

    # ---- raised paw, pads to camera: "stop, wasn't me" ----
    ellipse(128, 724, 104, 122, INK)
    ellipse(128, 724, 90, 108, ORANGE)
    ellipse(128, 762, 46, 38, PINK)                       # main pad
    for dx, dy in ((-58, 668), (-20, 642), (20, 642), (58, 668)):
        ellipse(128 + dx, dy, 21, 27, PINK)               # toe beans

    # ---- huge paw planted on the keys (still on J!) ----
    ellipse(824, 922, 164, 100, YELLOW)
    ellipse(824, 906, 150, 98, INK)
    ellipse(824, 900, 136, 86, ORANGE)
    for dx in (-92, -32, 32, 92):                         # toes pressing down
        ellipse(824 + dx, 972, 38, 34, INK)
        ellipse(824 + dx, 968, 30, 27, ORANGE)
        ellipse(824 + dx, 982, 15, 11, PINK)
    # sweat drop: caught!
    poly([(896, 396), (862, 462), (930, 462)], C(70, 170, 255))
    ellipse(896, 462, 34, 34, C(70, 170, 255))
    ellipse(884, 452, 10, 14, WHITE)
    # impact marks where paw meets key
    for x1, y1, x2, y2 in ((648, 848, 612, 798), (714, 830, 700, 772), (958, 838, 992, 788)):
        line(x1, y1, x2, y2, 16, RED)

def png_bytes():
    raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

def main():
    draw()
    data = png_bytes()
    assert W <= 1024 and H <= 1024, "dimension cap"
    assert len(data) <= 1_048_576, "size cap"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)

if __name__ == "__main__":
    main()
