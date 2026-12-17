#!/usr/bin/env python3
"""Sleepy owl barista pouring a crooked latte heart. Stdlib-only procedural PNG."""
import math, os, struct, zlib

S = 2                      # supersample factor
W = H = 1024 * S
buf = bytearray(W * H * 3)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

INK   = C("3b2416"); BROWN = C("8a5a33"); DBROWN = C("6b3f22")
CREAM = C("fff3d6"); BELLY = C("f7e3b8"); ORANGE = C("f59b23")
TEAL  = C("247a72"); DTEAL = C("175a54"); PINK = C("f2a18e")
RED   = C("c94f38"); DRED  = C("a63a28"); COFFEE = C("5a3418")
STEEL = C("c9d2d8"); DSTEEL= C("8fa0ab"); WHITE = C("ffffff")

def put(x, y, col, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            buf[i:i+3] = bytes(col)
        else:
            for k in range(3):
                buf[i+k] = int(buf[i+k] * (1-a) + col[k] * a)

def span(y, x0, x1, col, a=1.0):
    x0 = max(0, int(x0)); x1 = min(W-1, int(x1))
    if x1 < x0 or not (0 <= y < H):
        return
    i = (y * W + x0) * 3
    if a >= 1.0:
        buf[i:i + (x1-x0+1)*3] = bytes(col) * (x1-x0+1)
    else:
        for x in range(x0, x1+1):
            put(x, y, col, a)

def rect(x0, y0, x1, y1, col, a=1.0):
    for y in range(int(y0*S), int(y1*S)+1):
        span(y, x0*S, x1*S, col, a)

def ellipse(cx, cy, rx, ry, col, a=1.0, rot=0.0):
    cx, cy, rx, ry = cx*S, cy*S, rx*S, ry*S
    cr, sr = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry) + 2
    for y in range(int(cy-ext), int(cy+ext)+1):
        dy = y - cy
        # solve row extent numerically by scanning candidate span
        lo = hi = None
        for x in range(int(cx-ext), int(cx+ext)+1):
            dx = x - cx
            u = (dx*cr + dy*sr) / rx
            v = (-dx*sr + dy*cr) / ry
            if u*u + v*v <= 1.0:
                if lo is None: lo = x
                hi = x
        if lo is not None:
            span(y, lo, hi, col, a)

def circle(cx, cy, r, col, a=1.0):
    ellipse(cx, cy, r, r, col, a)

def polygon(pts, col, a=1.0):
    p = [(x*S, y*S) for x, y in pts]
    ys = [q[1] for q in p]
    for y in range(int(min(ys)), int(max(ys))+1):
        nodes = []
        for i in range(len(p)):
            x0, y0 = p[i]; x1, y1 = p[(i+1) % len(p)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y-y0) * (x1-x0) / (y1-y0))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            span(y, nodes[i], nodes[i+1], col, a)

def capsule(x0, y0, x1, y1, r, col, a=1.0):
    steps = max(2, int(math.hypot(x1-x0, y1-y0) * S / 2))
    for i in range(steps+1):
        t = i / steps
        circle(x0 + (x1-x0)*t, y0 + (y1-y0)*t, r, col, a)

def curve(pts, r, col, a=1.0):
    # quadratic/cubic Bezier through control points (3 or 4)
    for i in range(161):
        t = i / 160; mt = 1-t
        if len(pts) == 3:
            x = mt*mt*pts[0][0] + 2*mt*t*pts[1][0] + t*t*pts[2][0]
            y = mt*mt*pts[0][1] + 2*mt*t*pts[1][1] + t*t*pts[2][1]
        else:
            x = mt**3*pts[0][0] + 3*mt*mt*t*pts[1][0] + 3*mt*t*t*pts[2][0] + t**3*pts[3][0]
            y = mt**3*pts[0][1] + 3*mt*mt*t*pts[1][1] + 3*mt*t*t*pts[2][1] + t**3*pts[3][1]
        circle(x, y, r, col, a)

def ellipse_outline(cx, cy, rx, ry, r, col, a=1.0, rot=0.0, a0=0.0, a1=2*math.pi):
    cr, sr = math.cos(rot), math.sin(rot)
    n = max(60, int((rx+ry) * S))
    for i in range(n+1):
        t = a0 + (a1-a0) * i / n
        u, v = rx*math.cos(t), ry*math.sin(t)
        circle(cx + u*cr - v*sr, cy + u*sr + v*cr, r, col, a)

def rrect(x0, y0, x1, y1, rad, col, a=1.0):
    rect(x0+rad, y0, x1-rad, y1, col, a)
    rect(x0, y0+rad, x1, y1-rad, col, a)
    for cx, cy in ((x0+rad, y0+rad), (x1-rad, y0+rad), (x0+rad, y1-rad), (x1-rad, y1-rad)):
        circle(cx, cy, rad, col, a)

def heart(cx, cy, scale, col, rot=0.0, squash=1.0, skew=0.0):
    pts = []
    for i in range(140):
        t = 2*math.pi*i/140
        x = 16*math.sin(t)**3
        y = 13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)
        x, y = x*scale, -y*scale*squash
        x += skew*y
        cr, sr = math.cos(rot), math.sin(rot)
        pts.append((cx + x*cr - y*sr, cy + x*sr + y*cr))
    polygon(pts, col)

def background():
    top, bot = C("f9dfae"), C("f0b57e")
    for y in range(H):
        t = y / H
        col = tuple(int(top[k]*(1-t) + bot[k]*t) for k in range(3))
        span(y, 0, W-1, col)
    # big arched cafe window behind the owl
    rrect(90, 70, 700, 820, 300, C("ffeec4"))
    rrect(120, 100, 670, 820, 270, C("fff6da"))
    circle(560, 230, 78, C("ffd66e"))                 # morning sun
    ellipse(250, 250, 120, 42, WHITE, 0.75)
    ellipse(330, 225, 90, 38, WHITE, 0.75)
    rect(382, 105, 398, 820, C("e8c48d"))             # window mullions
    rect(125, 430, 665, 446, C("e8c48d"))
    # hanging lamp, top right
    capsule(880, 0, 880, 105, 5, INK)
    polygon([(815, 175), (945, 175), (905, 105), (855, 105)], TEAL)
    circle(880, 185, 26, C("ffd66e"))
    # shelf with cups, top right
    rect(745, 300, 985, 318, DBROWN)
    for x, col in ((770, RED), (845, TEAL), (920, ORANGE)):
        rrect(x, 255, x+52, 300, 10, col)
        ellipse_outline(x+58, 278, 14, 16, 6, col)
    # counter
    rect(0, 838, 1024, 1024, C("7a4a28"))
    rect(0, 838, 1024, 872, C("9a6536"))
    for x in range(60, 1024, 150):
        capsule(x, 895, x+80, 895, 5, C("65401f"), 0.6)

def owl():
    # ruffled ear tufts + one stray feather
    polygon([(215, 300), (165, 150), (255, 225), (270, 130), (330, 245)], DBROWN)
    polygon([(520, 245), (575, 130), (590, 230), (680, 155), (630, 305)], DBROWN)
    curve([(415, 190), (400, 110), (465, 75)], 13, DBROWN)
    circle(468, 74, 17, DBROWN)
    # body
    ellipse(415, 545, 245, 320, INK)
    ellipse(415, 540, 235, 310, BROWN)
    # speckled chest feathers above apron
    for x, y in ((300, 470), (380, 450), (470, 470), (340, 520), (440, 520)):
        ellipse(x, y, 26, 15, DBROWN, 0.55)
    # face discs
    ellipse(322, 360, 105, 115, CREAM)
    ellipse(508, 360, 105, 115, CREAM)
    ellipse(415, 445, 80, 62, CREAM)
    # left eye: half-shut, heavy lid (the sleepy gag)
    circle(322, 368, 52, WHITE)
    circle(330, 380, 30, INK)
    circle(340, 368, 10, WHITE)
    ellipse(322, 332, 58, 40, BROWN)                  # drooping lid
    ellipse_outline(322, 360, 54, 50, 7, INK, 1.0, 0.0, 0.15*math.pi, 0.9*math.pi)
    capsule(268, 352, 250, 338, 6, INK)               # lashes
    capsule(282, 368, 262, 362, 6, INK)
    # right eye: wide, glancing down at the mug
    circle(508, 362, 56, WHITE)
    ellipse_outline(508, 362, 56, 56, 6, INK)
    circle(528, 380, 31, INK)
    circle(540, 366, 11, WHITE)
    capsule(462, 292, 545, 278, 10, DBROWN)           # raised brow
    capsule(275, 300, 355, 322, 10, DBROWN)           # droopy brow
    # cheeks + beak
    ellipse(248, 452, 42, 26, PINK, 0.85)
    ellipse(585, 452, 42, 26, PINK, 0.85)
    polygon([(415, 425), (378, 458), (415, 492), (452, 458)], ORANGE)
    polygon([(415, 425), (378, 458), (452, 458)], C("ffb84d"))
    # sleep bubbles drifting from the droopy side
    for x, y, r in ((150, 300, 16), (112, 248, 24), (82, 182, 34)):
        circle(x, y, r, WHITE, 0.55)
        ellipse_outline(x, y, r, r, 4, C("d9a05f"), 0.8)
    # left wing hanging limp
    ellipse(195, 640, 72, 185, INK, 1.0, 0.28)
    ellipse(198, 638, 62, 175, DBROWN, 1.0, 0.28)
    for i in range(3):
        capsule(172+i*26, 730, 180+i*26, 795, 7, BROWN)
    # apron: strap, bib, skirt, pocket
    capsule(330, 500, 415, 565, 15, DTEAL)
    capsule(500, 500, 415, 565, 15, DTEAL)
    polygon([(300, 545), (530, 545), (575, 855), (255, 855)], INK)
    polygon([(308, 552), (522, 552), (565, 848), (265, 848)], TEAL)
    rect(300, 660, 532, 682, CREAM)                   # waistband stripe
    rrect(362, 712, 468, 800, 16, DTEAL)              # pocket
    rrect(362, 712, 468, 738, 12, CREAM)
    heart(415, 772, 1.15, CREAM)                      # little pocket heart
    circle(415, 585, 15, ORANGE)                      # button
    # feet on the counter
    for x in (320, 500):
        ellipse(x, 868, 52, 20, ORANGE)
        for dx in (-30, 0, 30):
            capsule(x+dx, 862, x+dx, 882, 7, C("d97e12"))

def pitcher_and_pour():
    # right wing reaching out, gripping the pitcher handle
    capsule(590, 620, 700, 520, 52, INK)
    capsule(592, 618, 700, 520, 43, DBROWN)
    for i in range(3):
        capsule(600+i*38, 612-i*34, 628+i*38, 580-i*34, 7, BROWN)
    # pitcher body, tilted toward the mug
    polygon([(655, 400), (800, 455), (775, 610), (640, 565)], INK)
    polygon([(662, 412), (788, 462), (765, 598), (650, 558)], STEEL)
    polygon([(662, 412), (720, 432), (700, 578), (650, 558)], C("e2eaef"))  # shine
    ellipse(728, 437, 72, 26, DSTEEL, 1.0, 0.36)      # rim
    ellipse(728, 437, 58, 19, C("fff6e8"), 1.0, 0.36) # steamed milk surface
    polygon([(788, 462), (855, 520), (800, 545), (765, 500)], STEEL)  # spout
    polygon([(788, 462), (855, 520), (812, 528)], DSTEEL)
    ellipse_outline(642, 495, 34, 50, 11, DSTEEL, 1.0, 0.3)   # handle
    # wing-tip feathers over the handle
    for i in range(3):
        ellipse(662+i*14, 482+i*20, 24, 12, DBROWN, 1.0, 0.7)
    # milk stream arcing into the mug + splash
    curve([(848, 525), (845, 620), (795, 705)], 11, WHITE)
    curve([(848, 525), (845, 620), (795, 705)], 5, C("ffe9c9"))
    for x, y, r in ((760, 712, 10), (822, 706, 8), (795, 692, 7)):
        circle(x, y, r, WHITE)

def mug():
    # handle behind body
    ellipse_outline(945, 835, 62, 82, 26, INK)
    ellipse_outline(945, 835, 62, 82, 18, DRED)
    # body
    rrect(585, 700, 945, 985, 70, INK)
    rrect(595, 710, 935, 975, 62, RED)
    rrect(625, 745, 680, 940, 26, C("dd7358"))        # shine
    # coffee surface
    ellipse(765, 712, 178, 56, INK)
    ellipse(765, 710, 168, 50, COFFEE)
    ellipse(765, 710, 150, 42, C("6e421f"))
    # THE crooked heart: squashed, skewed, tilted, off-centre
    heart(779, 715, 3.9, C("8a5a2b"), rot=0.24, squash=0.66, skew=0.34)
    heart(775, 711, 3.9, CREAM, rot=0.24, squash=0.66, skew=0.34)
    circle(712, 700, 9, CREAM)                        # stray milk blobs
    circle(852, 728, 7, CREAM)
    capsule(700, 726, 668, 738, 5, CREAM)             # drip escaping left
    # steam curls
    curve([(660, 660), (625, 600), (665, 545), (640, 490)], 10, WHITE, 0.75)
    curve([(905, 655), (940, 595), (900, 540), (928, 488)], 10, WHITE, 0.75)
    # saucer shadow
    ellipse(765, 992, 205, 24, C("5d3a1e"), 0.55)

def main():
    background()
    owl()
    mug()
    pitcher_and_pour()
    # downsample 2x2 -> 1024x1024
    out = bytearray(1024*1024*3)
    for y in range(1024):
        r0 = (2*y)*W*3; r1 = (2*y+1)*W*3; o = y*1024*3
        for x in range(1024):
            i0 = r0 + 6*x; i1 = r1 + 6*x; j = o + 3*x
            out[j]   = (buf[i0]   + buf[i0+3] + buf[i1]   + buf[i1+3]) // 4
            out[j+1] = (buf[i0+1] + buf[i0+4] + buf[i1+1] + buf[i1+4]) // 4
            out[j+2] = (buf[i0+2] + buf[i0+5] + buf[i1+2] + buf[i1+5]) // 4
    raw = b"".join(b"\x00" + bytes(out[y*1024*3:(y+1)*1024*3]) for y in range(1024))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    dest_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(dest_dir, exist_ok=True)
    with open(os.path.join(dest_dir, "entry.png"), "wb") as f:
        f.write(png)

if __name__ == "__main__":
    main()
