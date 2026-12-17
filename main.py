#!/usr/bin/env python3
"""Night Shift Operator - Crescent Visor, 03:00.
Pure-stdlib 1024x1024 PNG retro-futuristic mission patch: a robot
operator whose visor is a crescent moon, inside a stitched round patch
with an orbit ring. Bold silhouette, crisp lettering, 4 flat colours.
Deterministic, no network, no Pillow.
"""
import math, os, struct, zlib

SS = 2
W = H = 1024
FONT = {
 'A':["01110","10001","10001","11111","10001","10001","10001"],
 'C':["01110","10001","10000","10000","10000","10001","01110"],
 'E':["11111","10000","10000","11110","10000","10000","11111"],
 'F':["11111","10000","10000","11110","10000","10000","10000"],
 'G':["01110","10001","10000","10111","10001","10001","01111"],
 'H':["10001","10001","10001","11111","10001","10001","10001"],
 'I':["01110","00100","00100","00100","00100","00100","01110"],
 'K':["10001","10010","10100","11000","10100","10010","10001"],
 'L':["10000","10000","10000","10000","10000","10000","11111"],
 'M':["10001","11011","10101","10101","10001","10001","10001"],
 'N':["10001","11001","10101","10011","10001","10001","10001"],
 'O':["01110","10001","10001","10001","10001","10001","01110"],
 'P':["11110","10001","10001","11110","10000","10000","10000"],
 'R':["11110","10001","10001","11110","10100","10010","10001"],
 'S':["01111","10000","10000","01110","00001","00001","11110"],
 'T':["11111","00100","00100","00100","00100","00100","00100"],
 'U':["10001","10001","10001","10001","10001","10001","01110"],
 'V':["10001","10001","10001","10001","10001","01010","00100"],
 'W':["10001","10001","10001","10101","10101","10101","01010"],
 'Y':["10001","10001","01010","00100","00100","00100","00100"],
 '0':["01110","10001","10011","10101","11001","10001","01110"],
 '2':["01110","10001","00001","00110","01000","10000","11111"],
 '3':["11110","00001","00001","01110","00001","00001","11110"],
 '6':["01110","10000","10000","11110","10001","10001","01110"],
 ':':["00000","00100","00100","00000","00100","00100","00000"],
 ' ':["00000"]*7,
}

class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w*SS, h*SS
        self.buf = bytearray(bytes(bg) * (self.w*self.h))
    def _span(self, y, x0, x1, c):
        if y < 0 or y >= self.h: return
        x0 = max(0, x0); x1 = min(self.w-1, x1)
        if x1 < x0: return
        i = (y*self.w + x0)*3
        self.buf[i:i+(x1-x0+1)*3] = bytes(c)*(x1-x0+1)
    def rect(self, x, y, w, h, c):
        for yy in range(int(y*SS), int((y+h)*SS)):
            self._span(yy, int(x*SS), int((x+w)*SS)-1, c)
    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(int((cy-ry)*SS), int((cy+ry)*SS)+1):
            t = ((yy/SS)-cy)/ry
            if abs(t) >= 1: continue
            dx = rx*math.sqrt(1-t*t)
            self._span(yy, int((cx-dx)*SS), int((cx+dx)*SS), c)
    def circle(self, cx, cy, r, c): self.ellipse(cx, cy, r, r, c)
    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)*SS), int(max(ys)*SS)+1):
            y = yy/SS; xs = []
            for i in range(len(pts)):
                x1,y1 = pts[i]; x2,y2 = pts[(i+1)%len(pts)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
            xs.sort()
            for i in range(0, len(xs)-1, 2):
                self._span(yy, int(xs[i]*SS), int(xs[i+1]*SS), c)
    def capsule(self, x1, y1, x2, y2, r, c):
        steps = max(2, int(math.hypot(x2-x1, y2-y1)/3))
        for i in range(steps+1):
            t = i/steps
            self.circle(x1+(x2-x1)*t, y1+(y2-y1)*t, r, c)
    def rrect(self, x, y, w, h, r, c):
        self.rect(x+r, y, w-2*r, h, c); self.rect(x, y+r, w, h-2*r, c)
        for cx, cy in [(x+r,y+r),(x+w-r,y+r),(x+r,y+h-r),(x+w-r,y+h-r)]:
            self.circle(cx, cy, r, c)
    def text(self, s, cx, cy, scale, c):
        tw = len(s)*6*scale - scale
        x = cx - tw/2; y = cy - 3.5*scale
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == '1':
                        self.rect(x+col*scale, y+row*scale, scale, scale, c)
            x += 6*scale
    def star(self, cx, cy, s, c):
        self.poly([(cx,cy-s),(cx+s*0.28,cy-s*0.28),(cx+s,cy),(cx+s*0.28,cy+s*0.28),
                   (cx,cy+s),(cx-s*0.28,cy+s*0.28),(cx-s,cy),(cx-s*0.28,cy-s*0.28)], c)
    def save(self, path):
        w, h = self.w//SS, self.h//SS
        raw = bytearray()
        for y in range(h):
            raw.append(0)
            for x in range(w):
                r = g = b = 0
                for dy in range(SS):
                    base = ((y*SS+dy)*self.w + x*SS)*3
                    for dx in range(SS):
                        i = base + dx*3
                        r += self.buf[i]; g += self.buf[i+1]; b += self.buf[i+2]
                n = SS*SS
                raw += bytes((r//n, g//n, b//n))
        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data +
                    struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff))
        png = (b"\x89PNG\r\n\x1a\n" +
               chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) +
               chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
               chunk(b"IEND", b""))
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "wb") as f: f.write(png)
        return len(png)

NAVY=(16,24,54); FIELD=(22,42,84); CREAM=(246,231,200); ORANGE=(240,124,44)
TEAL=(64,190,178); GOLD=(248,196,84); INK=(12,16,36); RED=(224,76,60)

def draw():
    cv = Canvas(W, H, NAVY)
    # patch body: cream rim, stitched ring, navy field
    cv.circle(512, 512, 492, CREAM)
    cv.circle(512, 512, 458, ORANGE)
    cv.circle(512, 512, 434, FIELD)
    for i in range(72):  # stitch dashes on the rim
        a = 2*math.pi*i/72
        if i % 2 == 0:
            cv.capsule(512+475*math.cos(a), 512+475*math.sin(a),
                       512+475*math.cos(a+0.045), 512+475*math.sin(a+0.045), 5, NAVY)
    # retro horizon stripes low in the field (screen-print bands, clipped)
    for j, c in enumerate([TEAL, GOLD, ORANGE, RED]):
        y = 760 + j*28
        # chord band clipped by patch circle, drawn as wide ellipse slice
        for yy in range(int(y), int(y+16)):
            dy = yy-512
            if abs(dy) < 434:
                dx = math.sqrt(434*434-dy*dy)
                cv.rect(512-dx, yy, 2*dx, 1, c)
    # stars
    for (x, y, s) in [(250,300,18),(790,270,22),(700,190,14),(320,190,13),
                      (820,430,14),(205,470,15),(640,150,11),(390,140,11)]:
        cv.star(x, y, s, CREAM)
    for (x, y) in [(280,390),(760,360),(850,560),(180,600),(600,120),(450,110)]:
        cv.circle(x, y, 6, GOLD)
    # orbit ring behind operator (tilted ellipse, thick)
    pts = []
    for i in range(97):
        t = 2*math.pi*i/96
        x, y = 356*math.cos(t), 118*math.sin(t)
        a = math.radians(-18)
        pts.append((512 + x*math.cos(a)-y*math.sin(a),
                    500 + x*math.sin(a)+y*math.cos(a)))
    for i in range(len(pts)-1):
        cv.capsule(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], 9, GOLD)
    # satellite on the ring
    cv.rrect(806, 330, 64, 40, 8, CREAM)
    cv.rect(772, 338, 30, 24, TEAL); cv.rect(874, 338, 30, 24, TEAL)
    cv.circle(838, 350, 9, RED)
    # ---- operator: cream robot head, crescent-moon visor ----
    cv.rrect(362, 596, 300, 120, 40, TEAL)           # shoulders/suit
    cv.rrect(362, 596, 300, 120, 40, TEAL)
    cv.poly([(452,596),(572,596),(512,690)], CREAM)  # suit V
    cv.circle(512, 660, 20, ORANGE)                  # chest light
    cv.circle(512, 452, 196, INK)                    # helmet outline
    cv.circle(512, 452, 184, CREAM)                  # helmet
    cv.circle(330, 452, 34, ORANGE); cv.circle(694, 452, 34, ORANGE)  # ear pods
    cv.circle(330, 452, 15, NAVY); cv.circle(694, 452, 15, NAVY)
    cv.capsule(512, 268, 512, 222, 8, CREAM)         # antenna
    cv.star(512, 208, 22, GOLD)
    # visor: dark rounded field, crescent moon + star eye inside
    cv.rrect(392, 356, 240, 176, 80, NAVY)
    cv.circle(478, 444, 66, GOLD)                    # moon disc
    cv.circle(512, 424, 58, NAVY)                    # bite -> crescent
    cv.star(566, 412, 24, CREAM)                     # star eye
    cv.circle(566, 486, 10, TEAL)
    cv.capsule(448, 500, 520, 500, 7, TEAL)          # calm mouth line
    # headset mic
    cv.capsule(694, 486, 620, 540, 8, ORANGE)
    cv.circle(612, 542, 14, ORANGE)
    # coffee mug in hand, low right (night-shift gear)
    cv.rrect(668, 648, 74, 62, 10, RED)
    cv.ellipse(756, 679, 22, 26, RED); cv.ellipse(756, 679, 12, 16, FIELD)
    cv.rect(668, 648, 74, 14, CREAM)
    cv.capsule(692, 624, 692, 600, 5, CREAM); cv.capsule(718, 624, 718, 600, 5, CREAM)
    # banners: crisp lettering
    cv.rrect(262, 96, 500, 84, 20, ORANGE)
    cv.text("NIGHT SHIFT", 512, 140, 7, NAVY)
    cv.rrect(312, 838, 400, 84, 20, CREAM)
    cv.text("OPERATOR", 512, 882, 7, NAVY)
    cv.rrect(427, 726, 170, 52, 24, NAVY)
    cv.text("03:00", 512, 754, 5, GOLD)
    cv.star(238, 140, 16, GOLD); cv.star(786, 140, 16, GOLD)
    return cv

if __name__ == "__main__":
    n = draw().save("/output/entry.png")
    print("wrote /output/entry.png", n, "bytes")
