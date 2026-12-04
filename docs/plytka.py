"""Perfboard layout for the PC255 / LYWSD03MMC interface (2.54 mm, single-sided pads).

Grid: col 0..21 (left -> right, top view), row 0..15 (top -> bottom).
Top half = thermometer side, bottom half = intercom side, optocouplers bridge rows 7 / 10.

Hook module, rev. 2 (2026-12-04): PC817 #2 is cut out and PC817 #3 drives BC547 #3 on the
intercom side (Darlington, as in the Miwi design). Two PC817 outputs alone did not pass
enough current for the central to see the handset lifted. B5 is the plus side of the line.
The PDF starts with the rework of an already built board.
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

NC, NR = 22, 16

# ---------------------------------------------------------------- layout
def run(*pts):  # expand corner points into a hole-by-hole path
    out = [pts[0]]
    for (x1, y1) in pts[1:]:
        x0, y0 = out[-1]
        assert x0 == x1 or y0 == y1, (pts, x1, y1)
        while (x0, y0) != (x1, y1):
            x0 += (x1 > x0) - (x1 < x0); y0 += (y1 > y0) - (y1 < y0); out.append((x0, y0))
    return out

# net: (colour, label, [paths])
RED = (.85, .1, .1); BLK = (.1, .1, .1); BLUE = (.1, .3, .85); ORG = (.9, .5, 0); PUR = (.5, .2, .65)
PINK = (.9, .35, .6); GRN = (0, .55, .2); BRN = (.55, .33, .1); OLV = (.45, .55, 0); CYAN = (0, .55, .7)
NETS = {
    '+3V':      (RED, '+3V', [run((0, 0), (18, 0))]),
    'GND':      (BLK, 'GND', [run((0, 2), (20, 2)), run((3, 2), (3, 7)), run((11, 2), (11, 3)), run((20, 2), (20, 3))]),
    'P8':       (BLUE, 'P8', [run((1, 7), (2, 7))]),
    'R_A':      (OLV, 'dzwonek: 1 kΩ → nóżka 1', [run((0, 10), (2, 10), (2, 11))]),
    'R_K':      (BRN, 'dzwonek: nóżka 2', [run((3, 10), (3, 14), (2, 14)), run((3, 14), (3, 15))]),
    'GD1':      (GRN, 'GD', [run((0, 14), (0, 15))]),
    'H_A1':     (PINK, '', [run((6, 6), (6, 7))]),
    'H_A2':     (PINK, '', [run((9, 6), (9, 7))]),
    'H_K':      (ORG, 'katody → kolektor', [run((5, 7), (5, 5), (11, 5)), run((8, 5), (8, 7))]),
    'H_B':      (PUR, 'baza', [run((11, 4), (12, 4))]),
    'P9':       (BLUE, 'P9', [run((12, 8), (12, 9))]),
    'B4':       (GRN, 'B4 (minus)', [run((6, 10), (7, 10)), run((7, 10), (7, 12))]),
    'H_DB':     (CYAN, 'baza BC547 #3', [run((8, 10), (8, 11))]),
    'B5':       (BRN, 'B5 (plus)', [run((5, 10), (5, 13), (9, 13), (9, 10)), run((7, 13), (7, 14)), run((8, 12), (8, 13))]),
    'K_A1':     (PINK, '', [run((15, 6), (15, 7))]),
    'K_A2':     (PINK, '', [run((18, 6), (18, 7))]),
    'K_K':      (ORG, 'katody → kolektor', [run((14, 7), (14, 5), (20, 5)), run((17, 5), (17, 7))]),
    'K_B':      (PUR, 'baza', [run((20, 4), (21, 4))]),
    'P7':       (BLUE, 'P7', [run((21, 8), (21, 9))]),
    'C1':       (GRN, 'C1', [run((15, 10), (17, 10)), run((16, 10), (16, 11))]),
    'C2':       (BRN, 'C2', [run((14, 10), (14, 13), (18, 13), (18, 10)), run((16, 13), (16, 14))]),
}

# optocouplers: pins {n: (col,row)}; rot 'cw' = LED on top (thermometer side), 'ccw' = LED at bottom
def opto_pins(c, rot):
    if rot == 'cw':
        return {2: (c, 7), 1: (c + 1, 7), 3: (c, 10), 4: (c + 1, 10)}
    return {4: (c, 7), 3: (c + 1, 7), 1: (c, 10), 2: (c + 1, 10)}

OPTOS = [('PC817 #1', opto_pins(2, 'ccw')), ('PC817 #3', opto_pins(8, 'cw')),
         ('PC817 #4', opto_pins(14, 'cw')), ('PC817 #5', opto_pins(17, 'cw'))]
CUT = ('PC817 #2', opto_pins(5, 'cw'))  # rev. 2: cut out, its leg stubs stay in the old pads
RES = [('1 kΩ', (0, 10), (0, 14)), ('220 Ω', (6, 0), (6, 6)), ('220 Ω', (9, 0), (9, 6)),
       ('220 Ω', (15, 0), (15, 6)), ('220 Ω', (18, 0), (18, 6)), ('2,2 kΩ', (12, 4), (12, 8)), ('2,2 kΩ', (21, 4), (21, 8))]
DIODE = ('BYD11J', (2, 14), (2, 11))  # anode, cathode
TRANS = [('BC547 #1', 11), ('BC547 #2', 20)]  # E row 3, B row 4, C row 5, flat side facing right
# rev. 2, intercom side: E and C straight in row 12, flat side towards the optos, B bent forward to row 11
Q3 = ('BC547 #3', {'E': (7, 12), 'B': (8, 11), 'C': (8, 12)})
NEW_BRIDGES = [((8, 10), (8, 11)), ((8, 12), (8, 13)), ((7, 11), (7, 12))]  # 1: B - #3 E, 2: C - B5, 3: E - B4
CUT_LINK = ((7, 10), (8, 10))  # old link #3 E - B4, removed
WIRES = [('+3V', (0, 0), 'plus baterii', 't'), ('GND', (0, 2), 'minus baterii', 't'), ('P8', (1, 7), 'termometr', 't'),
         ('P9', (12, 9), 'termometr', 't'), ('P7', (21, 9), 'termometr', 't'),
         ('GD', (0, 15), 'otworek 1', 'd'), ('GD', (3, 15), 'otworek 2', 'd'), ('B4', (7, 11), 'widełki', 'd'),
         ('B5', (7, 14), 'widełki', 'd'), ('C1', (16, 11), 'SW1', 'd'), ('C2', (16, 14), 'SW1', 'd')]

# expected connectivity (from schemat-montazu.pdf), checked below
EXPECT = {
    '+3V': [(6, 0), (9, 0), (15, 0), (18, 0), (0, 0)],
    'GND': [(0, 2), (3, 7), (11, 3), (20, 3)],                       # wire, #1 E, Q1 E, Q2 E
    'P8': [(2, 7), (1, 7)],                                           # #1 C, wire
    'R_A': [(2, 10), (0, 10), (2, 11)],                               # #1 pin1, 1k, diode K
    'R_K': [(3, 10), (2, 14), (3, 15)],                               # #1 pin2, diode A, GD wire 2
    'GD1': [(0, 14), (0, 15)],
    'H_A1': [(6, 6), (6, 7)], 'H_A2': [(9, 6), (9, 7)],
    'H_K': [(5, 7), (8, 7), (11, 5)], 'H_B': [(11, 4), (12, 4)], 'P9': [(12, 8), (12, 9)],
    'B4': [(7, 11), (7, 12), (6, 10)],                     # wire, Q3 E, stub of #2 C
    'H_DB': [(8, 10), (8, 11)],                             # #3 E, Q3 B
    'B5': [(9, 10), (8, 12), (7, 14), (5, 10)],             # #3 C, Q3 C, wire, stub of #2 E
    'K_A1': [(15, 6), (15, 7)], 'K_A2': [(18, 6), (18, 7)],
    'K_K': [(14, 7), (17, 7), (20, 5)], 'K_B': [(20, 4), (21, 4)], 'P7': [(21, 8), (21, 9)],
    'C1': [(15, 10), (17, 10), (16, 11)], 'C2': [(14, 10), (18, 10), (16, 14)],
}

def check():
    owner = {}
    for n, (_, _, paths) in NETS.items():
        for p in paths:
            for a, b in zip(p, p[1:]):
                assert abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
            for h in p:
                assert 0 <= h[0] < NC and 0 <= h[1] < NR, (n, h)
                assert owner.get(h, n) == n, f'short: {h} in {owner.get(h)} and {n}'
                owner[h] = n
    # every component leg / wire sits in a net, and nets match EXPECT
    legs = [h for _, pins in OPTOS for h in pins.values()] + [h for _, a, b in RES for h in (a, b)] + \
           [DIODE[1], DIODE[2]] + [(c, r) for _, c in TRANS for r in (3, 4, 5)] + list(Q3[1].values()) + \
           [w[1] for w in WIRES]
    assert len(legs) == len(set(legs)), 'two legs in one hole'
    for h in legs:
        assert h in owner, f'leg {h} not connected'
    for n, hs in EXPECT.items():
        for h in hs:
            assert owner.get(h) == n, f'{h} expected in {n}, got {owner.get(h)}'
        # connectivity
        cells = {h for p in NETS[n][2] for h in p}; seen = {hs[0]}; todo = [hs[0]]
        while todo:
            x, y = todo.pop()
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + d[0], y + d[1])
                if q in cells and q not in seen: seen.add(q); todo.append(q)
        assert seen == cells, f'{n} not connected'
    # isolation: no intercom-side net within 1 hole of a thermometer-side net
    thermo = {'+3V', 'GND', 'P8', 'H_A1', 'H_A2', 'H_K', 'H_B', 'P9', 'K_A1', 'K_A2', 'K_K', 'K_B', 'P7'}
    for h, n in owner.items():
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                m = owner.get((h[0] + dx, h[1] + dy))
                if m and (m in thermo) != (n in thermo):
                    raise AssertionError(f'isolation {h} {n} / {m}')
    return owner

OWNER = check()

# ---------------------------------------------------------------- drawing
pdfmetrics.registerFont(TTFont('A', '/System/Library/Fonts/Supplemental/Arial.ttf'))
pdfmetrics.registerFont(TTFont('AB', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'))
W, H = landscape(A4)
OUT = os.path.join(HERE, 'montaz-na-plytce.pdf')
c = canvas.Canvas(OUT, pagesize=(W, H)); c.setTitle('Domofon PC255 – montaż na płytce uniwersalnej'); c.setAuthor('')
P = 24; X0 = 80; YT = H - 100
GREY = colors.Color(.45, .45, .45)

def col(t): return colors.Color(*t)
def txt(x, y, s, size=10, font='A', cl=colors.black, anchor='l'):
    c.setFont(font, size); c.setFillColor(cl)
    {'l': c.drawString, 'r': c.drawRightString, 'c': c.drawCentredString}[anchor](x, y, s)

class View:
    def __init__(self, mirror, x0=None, yt=None, p=None, c0=0, r0=0, nc=NC):
        self.m = mirror; self.x0 = X0 if x0 is None else x0; self.yt = YT if yt is None else yt
        self.p = P if p is None else p; self.c0, self.r0, self.nc = c0, r0, nc
    def xy(self, cx, ry):
        cx -= self.c0; ry -= self.r0
        if self.m: cx = self.nc - 1 - cx
        return self.x0 + self.p / 2 + cx * self.p, self.yt - self.p / 2 - ry * self.p

def board(v, title):
    c.setFillColor(colors.Color(.96, .93, .84)); c.setStrokeColor(colors.Color(.6, .55, .4)); c.setLineWidth(1)
    c.rect(X0, YT - NR * P, NC * P, NR * P, fill=1)
    c.setStrokeColor(colors.Color(.75, .6, .4)); c.setLineWidth(1)
    for cx in range(NC):
        for ry in range(NR):
            x, y = v.xy(cx, ry); c.setFillColor(colors.white); c.circle(x, y, 2.6, fill=1)
    # corner marker A = top-left in top view
    c.setStrokeColor(col(RED)); c.setLineWidth(2.5)
    corner_x = X0 + NC * P if v.m else X0
    d = -1 if v.m else 1
    c.line(corner_x, YT, corner_x + d * 22, YT); c.line(corner_x, YT, corner_x, YT - 22)
    c.setFillColor(col(RED)); c.circle(corner_x - d * 9, YT + 9, 7, fill=1, stroke=0)
    txt(corner_x - d * 9, YT + 5.5, 'A', 9, 'AB', colors.white, 'c')
    # side labels
    yb = (v.xy(0, 8)[1] + v.xy(0, 9)[1]) / 2
    c.setStrokeColor(GREY); c.setDash(4, 3); c.setLineWidth(.8)
    c.line(X0 - 30, yb, X0 + NC * P + 6, yb); c.setDash()
    xs = X0 + NC * P + 16 if v.m else X0 - 16
    for s, yc in (('TERMOMETR ↑', yb + 50), ('DOMOFON ↓', yb - 50)):
        c.saveState(); c.translate(xs, yc); c.rotate(90); txt(0, -3, s, 9, 'AB', GREY, 'c'); c.restoreState()
    txt(X0, H - 40, title[0], 19, 'AB'); txt(X0, H - 58, title[1], 10.5, 'A', GREY)
    txt(W - 30, 16, 'Domofon PC255S V1.1 + LYWSD03MMC — płytka uniwersalna 2,54 mm, 22 × 16 oczek', 8, 'A', GREY, 'r')

BANDS = {'1 kΩ': [(.55, .27, .07), (0, 0, 0), (.85, .1, .1)], '220 Ω': [(.85, .1, .1), (.85, .1, .1), (.55, .27, .07)],
         '2,2 kΩ': [(.85, .1, .1), (.85, .1, .1), (.85, .1, .1)]}

def lead(v, a, b, w=1.6, cl=colors.Color(.55, .55, .55)):
    c.setStrokeColor(cl); c.setLineWidth(w); c.line(*v.xy(*a), *v.xy(*b))

def resistor(v, val, a, b, ghost=False):
    P = v.p
    (x1, y1), (x2, y2) = v.xy(*a), v.xy(*b)
    if ghost:
        c.setStrokeColor(colors.Color(.6, .6, .6)); c.setDash(2, 2); c.setLineWidth(.8)
    else:
        lead(v, a, b)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2; L, Wd = 2.3 * P, .62 * P
    c.saveState(); c.translate(mx, my)
    if x1 == x2: c.rotate(90)
    if ghost:
        c.roundRect(-L / 2, -Wd / 2, L, Wd, 3, fill=0); c.restoreState(); c.setDash(); return
    c.setFillColor(colors.Color(.93, .86, .7)); c.setStrokeColor(colors.black); c.setLineWidth(.8)
    c.roundRect(-L / 2, -Wd / 2, L, Wd, 4, fill=1)
    for i, bnd in enumerate(BANDS[val] + [(.8, .65, .1)]):
        c.setFillColor(colors.Color(*bnd)); bx = -L / 2 + 8 + i * 8 + (7 if i == 3 else 0)
        c.rect(bx, -Wd / 2, 4.2, Wd, stroke=0, fill=1)
    c.restoreState()
    if x1 == x2 and val == '220 Ω':
        txt(mx - 11, my - 3, val, 9, 'AB', anchor='r')
    elif x1 == x2:
        txt(mx + 11, my - 3, val, 9, 'AB')
    else:
        txt(mx, my + 10, val, 9, 'AB', anchor='c')

def opto(v, name, pins, ghost=False):
    P = v.p
    xs = [v.xy(*p)[0] for p in pins.values()]; ys = [v.xy(*p)[1] for p in pins.values()]
    x0, x1 = min(xs) - .55 * P, max(xs) + .55 * P; y0, y1 = min(ys) + .3 * P, max(ys) - .3 * P
    if ghost:
        c.setStrokeColor(colors.Color(.6, .6, .6)); c.setDash(2, 2); c.setLineWidth(.8)
        c.rect(x0, y0, x1 - x0, y1 - y0, fill=0); c.setDash()
        txt((x0 + x1) / 2, (y0 + y1) / 2 - 3, name.split()[1], 8, 'A', GREY, 'c'); return
    for p in pins.values():
        x, y = v.xy(*p); c.setFillColor(colors.Color(.65, .65, .65))
        c.rect(x - 3, min(y, (y0 + y1) / 2), 6, abs(y - (y0 + y1) / 2), fill=1, stroke=0)
    c.setFillColor(colors.Color(.15, .15, .15)); c.setStrokeColor(colors.black); c.roundRect(x0, y0, x1 - x0, y1 - y0, 3, fill=1)
    px, py = v.xy(*pins[1]); dy = -1 if py > (y0 + y1) / 2 else 1
    c.setFillColor(colors.white); c.circle(px, py + dy * 10, 3.4, fill=1, stroke=0)
    txt((x0 + x1) / 2, (y0 + y1) / 2 - 3, name.split()[1], 10, 'AB', colors.white, 'c')
    for n, p in pins.items():
        x, y = v.xy(*p); txt(x + 6, y + (5 if y > (y0 + y1) / 2 else -11), str(n), 7.5, 'AB', col(BLUE))

def diode(v, a, k, ghost=False):
    (xa, ya), (xk, yk) = v.xy(*a), v.xy(*k)
    if ghost:
        c.setStrokeColor(colors.Color(.6, .6, .6)); c.setDash(2, 2); c.setLineWidth(.8)
        c.rect(xa - 5, (ya + yk) / 2 - 18, 10, 36, fill=0); c.setDash(); return
    lead(v, a, k)
    my = (ya + yk) / 2; c.setFillColor(colors.Color(.8, .45, .3)); c.setStrokeColor(colors.black); c.setLineWidth(.8)
    c.rect(xa - 5, my - 18, 10, 36, fill=1)
    c.setFillColor(colors.black); band = my + 11 if yk > ya else my - 18
    c.rect(xa - 5, band, 10, 7, fill=1, stroke=0)
    txt(xa + 9, my + 4, 'BYD11J', 8.5, 'AB'); txt(xa + 9, my - 7, 'pasek u góry', 8, 'A', GREY)

def bc547(v, name, cx, ghost=False):
    P = v.p
    (xe, ye), (xc, yc) = v.xy(cx, 3), v.xy(cx, 5)
    flat = xe + (-.38 * P if v.m else .38 * P); bulge = -1 if not v.m else 1
    if ghost:
        c.setStrokeColor(colors.Color(.6, .6, .6)); c.setDash(2, 2); c.setLineWidth(.8)
    else:
        c.setFillColor(colors.Color(.15, .15, .15)); c.setStrokeColor(colors.black); c.setLineWidth(.8)
    p = c.beginPath(); top, bot = ye + .55 * P, yc - .55 * P
    p.moveTo(flat, top); p.lineTo(flat, bot)
    p.curveTo(flat + bulge * 1.5 * P, bot, flat + bulge * 1.5 * P, top, flat, top); p.close()
    c.drawPath(p, fill=0 if ghost else 1, stroke=1); c.setDash()
    if ghost: return
    for r, l in zip((3, 4, 5), 'EBC'):
        x, y = v.xy(cx, r); c.setFillColor(colors.Color(.7, .7, .7)); c.circle(x, y, 2.4, fill=1, stroke=0)
        txt(x - 9, y - 3, l, 9, 'AB', colors.white, 'c')
    txt(flat - .9 * P, bot - 11, name, 8, 'AB', anchor='c')
    txt(flat - .9 * P, bot - 21, 'płaska strona', 7.5, 'A', GREY, 'c'); txt(flat - .9 * P, bot - 30, 'w prawo →', 7.5, 'A', GREY, 'c')

def wire_tag(v, label, h, sub, side, colr):
    x, y = v.xy(*h)
    c.setStrokeColor(colr); c.setLineWidth(2.2); c.setFillColor(colors.white); c.circle(x, y, 6.5, fill=1)
    c.setFillColor(colr); c.circle(x, y, 2.6, fill=1, stroke=0)
    return x, y

def tag_label(x, y, label, sub, colr, dx, dy):
    tx, ty = x + dx, y + dy
    c.setStrokeColor(colr); c.setLineWidth(1); c.line(x, y, tx, ty)
    c.setFont('AB', 10); wtxt = max(c.stringWidth(label, 'AB', 10), c.stringWidth(sub, 'A', 7))
    bx = tx - wtxt / 2 - 4
    c.setFillColor(colors.white); c.setStrokeColor(colr); c.setLineWidth(1.4)
    c.roundRect(bx, ty - 14, wtxt + 8, 25, 3, fill=1)
    txt(tx, ty - 1, label, 10, 'AB', colr, 'c'); txt(tx, ty - 10, sub, 7, 'A', GREY, 'c')

# label offsets (top view, in pt); bottom view mirrors dx
TAGOFF = {(0, 0): (40, 26), (0, 2): (-44, 0), (1, 7): (4, 44), (12, 9): (32, -14), (21, 9): (-34, -16),
          (0, 15): (-8, -34), (3, 15): (14, -34), (7, 11): (-40, 22), (7, 14): (8, -32), (16, 11): (30, -6), (16, 14): (8, -32)}

TAGOFF_M = {(7, 11): (0, 50)}  # bottom view overrides (already mirrored)

def all_tags(v):
    for label, h, sub, side in WIRES:
        colr = col(NETS[OWNER[h]][0])
        x, y = wire_tag(v, label, h, sub, side, colr)
        dx, dy = TAGOFF[h]; dx = -dx if v.m else dx
        if v.m and h in TAGOFF_M: dx, dy = TAGOFF_M[h]
        tag_label(x, y, label, sub, colr, dx, dy)


def bc547_l(v, name, legs, ghost=False):
    """BC547 with E and C straight in one row and B bent forward (towards the flat side)."""
    P = v.p
    (xe, ye), (xc, yc), (xb, yb) = v.xy(*legs['E']), v.xy(*legs['C']), v.xy(*legs['B'])
    mx = (xe + xc) / 2; d = 1 if yb > ye else -1
    flat = ye + d * .42 * P; back = ye - d * 1.05 * P; hw = .88 * P
    def body():
        pth = c.beginPath(); pth.moveTo(mx - hw, flat); pth.lineTo(mx + hw, flat)
        pth.curveTo(mx + hw, back, mx - hw, back, mx - hw, flat); pth.close(); return pth
    if ghost:
        c.setStrokeColor(colors.Color(.6, .6, .6)); c.setDash(2, 2); c.setLineWidth(.8)
        c.drawPath(body(), fill=0, stroke=1); c.setDash(); return
    c.setStrokeColor(colors.Color(.55, .55, .55)); c.setLineWidth(2.4); c.line(mx, flat, xb, yb)
    c.setFillColor(colors.Color(.15, .15, .15)); c.setStrokeColor(colors.black); c.setLineWidth(.8)
    c.drawPath(body(), fill=1, stroke=1)
    for l in 'EBC':
        x, y = v.xy(*legs[l]); c.setFillColor(colors.Color(.7, .7, .7)); c.circle(x, y, 2.4, fill=1, stroke=0)
        if l == 'B': txt(x + 6, y + 3, 'B', 9, 'AB')
        else: txt(x, y - 12, l, 9, 'AB', colors.white, 'c')

def cut_opto(v, name, pins):
    """PC817 #2 as it sits on the built board, crossed out."""
    P = v.p
    opto(v, name, pins)
    xs = [v.xy(*q)[0] for q in pins.values()]; ys = [v.xy(*q)[1] for q in pins.values()]
    x0, x1 = min(xs) - .55 * P, max(xs) + .55 * P; y0, y1 = min(ys) + .3 * P, max(ys) - .3 * P
    c.setStrokeColor(col(RED)); c.setLineWidth(3); c.line(x0 - 4, y0 - 4, x1 + 4, y1 + 4); c.line(x0 - 4, y1 + 4, x1 + 4, y0 - 4)
    c.setFont('AB', 9); w = c.stringWidth('WYTNIJ', 'AB', 9); xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    c.setFillColor(colors.white); c.setStrokeColor(col(RED)); c.setLineWidth(1.2)
    c.roundRect(xm - w / 2 - 3, ym - 15, w + 6, 13, 2, fill=1); txt(xm, ym - 12, 'WYTNIJ', 9, 'AB', col(RED), 'c')

def zoom_area(v, c0, c1, r0, r1, title):
    P = v.p
    xs = [v.xy(c0, r0)[0], v.xy(c1, r0)[0]]
    xl, xr = min(xs) - P / 2, max(xs) + P / 2
    yt, yb = v.xy(c0, r0)[1] + P / 2, v.xy(c0, r1)[1] - P / 2
    c.setFillColor(colors.Color(.96, .93, .84)); c.setStrokeColor(colors.Color(.6, .55, .4)); c.setLineWidth(1)
    c.rect(xl, yb, xr - xl, yt - yb, fill=1)
    c.setStrokeColor(colors.Color(.75, .6, .4))
    for cx in range(c0, c1 + 1):
        for ry in range(r0, r1 + 1):
            x, y = v.xy(cx, ry); c.setFillColor(colors.white); c.circle(x, y, 2.6, fill=1)
    ym = (v.xy(c0, 8)[1] + v.xy(c0, 9)[1]) / 2
    c.setStrokeColor(GREY); c.setDash(4, 3); c.setLineWidth(.8); c.line(xl - 6, ym, xr + 6, ym); c.setDash()
    txt(xl - 8, ym + 4, 'termometr ↑', 7.5, 'A', GREY, 'r'); txt(xl - 8, ym - 11, 'domofon ↓', 7.5, 'A', GREY, 'r')
    txt((xl + xr) / 2, yt + 12, title[0], 11, 'AB', anchor='c'); txt((xl + xr) / 2, yt + 2, title[1], 8, 'A', GREY, 'c')

def zoom_nets(v, inside):
    for a, b in NEW_BRIDGES:
        c.setStrokeColor(colors.Color(1, .82, .1)); c.setLineWidth(15); c.setLineCap(1); c.line(*v.xy(*a), *v.xy(*b))
    for n, (clr, label, paths) in NETS.items():
        c.setStrokeColor(col(clr)); c.setLineWidth(7); c.setLineCap(1)
        for pth in paths:
            for a, b in zip(pth, pth[1:]):
                if inside(a) and inside(b): c.line(*v.xy(*a), *v.xy(*b))
    c.setLineCap(0)
    a, b = CUT_LINK
    c.setStrokeColor(colors.Color(.6, .6, .6)); c.setLineWidth(3); c.setDash(3, 2); c.line(*v.xy(*a), *v.xy(*b)); c.setDash()
    for h, n in OWNER.items():
        if inside(h):
            x, y = v.xy(*h); c.setFillColor(colors.Color(.75, .75, .78)); c.setStrokeColor(col(NETS[n][0])); c.setLineWidth(1.5)
            c.circle(x, y, 4.2, fill=1)
    x, y = v.xy((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    c.setStrokeColor(col(RED)); c.setLineWidth(2.8); c.line(x - 6, y - 6, x + 6, y + 6); c.line(x - 6, y + 6, x + 6, y - 6)
    for i, (a, b) in enumerate(NEW_BRIDGES, 1):
        x, y = v.xy((a[0] + b[0]) / 2 + (.5 if a[0] >= 8 else -.5), (a[1] + b[1]) / 2)
        c.setFillColor(colors.black); c.circle(x, y, 6.5, fill=1, stroke=0); txt(x, y - 3, str(i), 8.5, 'AB', colors.white, 'c')

# ---------------- page 1: rework of the built board (hook module only)
ZC0, ZC1, ZR0, ZR1, ZP = 4, 10, 6, 15, 28
inside = lambda h: ZC0 <= h[0] <= ZC1 and ZR0 <= h[1] <= ZR1
ZYT = H - 118
txt(40, H - 40, 'Przeróbka modułu widełek na gotowej płytce', 19, 'AB')
txt(40, H - 58, 'Tylko fragment z modułem widełek. Szukaj go po przewodach B4 i B5, róg A nie jest potrzebny. '
    'Reszta płytki zostaje bez zmian.', 10, 'A', GREY)
vt = View(False, x0=60, yt=ZYT, p=ZP, c0=ZC0, r0=ZR0, nc=ZC1 - ZC0 + 1)
zoom_area(vt, ZC0, ZC1, ZR0, ZR1, ('Od GÓRY', 'strona elementów'))
cut_opto(vt, *CUT); opto(vt, 'PC817 #3', dict(OPTOS)['PC817 #3'])
e, cc = vt.xy(*Q3[1]['E']), vt.xy(*Q3[1]['C'])
c.setFillColor(colors.Color(1, .9, .45)); c.roundRect(e[0] - 22, e[1] - 30, cc[0] - e[0] + 44, 58, 8, fill=1, stroke=0)
bc547_l(vt, *Q3)
x9 = vt.xy(9.3, 12)[0]; txt(x9, e[1] + 2, 'NOWY', 9, 'AB', col(ORG)); txt(x9, e[1] - 9, 'BC547 #3', 8, 'AB')
for h, lab, dx, dy in (((7, 11), 'B4', -100, 6), ((7, 14), 'B5', -64, -26)):
    colr = col(NETS[OWNER[h]][0]); x, y = wire_tag(vt, lab, h, '', '', colr); tag_label(x, y, lab, 'przewód', colr, dx, dy)
vb = View(True, x0=310, yt=ZYT, p=ZP, c0=ZC0, r0=ZR0, nc=ZC1 - ZC0 + 1)
zoom_area(vb, ZC0, ZC1, ZR0, ZR1, ('Od SPODU', 'płytka odwrócona, strona lutowania'))
opto(vb, CUT[0], CUT[1], ghost=True); opto(vb, 'PC817 #3', dict(OPTOS)['PC817 #3'], ghost=True); bc547_l(vb, *Q3, ghost=True)
zoom_nets(vb, inside)
for h, lab, dx, dy in (((7, 11), 'B4', 100, 6), ((7, 14), 'B5', 64, -26)):
    colr = col(NETS[OWNER[h]][0]); x, y = wire_tag(vb, lab, h, '', '', colr); tag_label(x, y, lab, 'przewód', colr, dx, dy)
yl = ZYT - (ZR1 - ZR0 + 1) * ZP - 16
txt(60, yl, 'Od spodu: czerwony X = przeciąć. Pogrubione na żółtym tle z numerem = nowe mostki cyny. Reszta ścieżek bez zmian.', 8.5, 'A', GREY)
txt(60, yl - 26, 'Test przy prawdziwym dzwonku', 12, 'AB'); yy = yl - 44
for s_ in ['1. Ktoś dzwoni z dołu. Miernik 20 V DC: czerwona sonda na lut przewodu B5, czarna na lut B4 (na module).',
           '    Ma być kilka–kilkanaście V, bez minusa. Ten pomiar jest dla pewności, można go pominąć.',
           '2. Klikasz otwieranie w HA: dzwonek cichnie (miernik spada poniżej ok. 1 V), po 1–3 s drzwi się otwierają.',
           '3. Jeśli w punkcie 1 był minus albo dzwonek nie cichnie: zamień miejscami przewody B4 i B5 w oczkach modułu.']:
    txt(60, yy, s_, 9.5); yy -= 13
xt = 560; yy = H - 100
STEPS = [('Zanim zaczniesz', ['Wyjmij baterię termometru. Moduł może zostać', 'przylutowany do domofonu: przypadkowe zwarcie',
                              'B4 z B5 to to samo, co podniesiona słuchawka.', 'Z lutownicą nie zbliżaj się do U+ / U−.']),
         ('1. Wytnij PC817 #2', ['To transoptor dalej od BC547 #1 i rezystora 2,2 kΩ.', 'Obcinaczkami, wszystkie 4 nóżki tuż przy',
                                 'korpusie. Kikuty zostają w lutach i nie szkodzą.']),
         ('2. Przetnij jedno połączenie (czerwony X)', ['Od spodu, między nóżką 3 PC817 #3 (emiter)',
                                                        'a polem obok, w stronę przewodu B4. Kroplę cyny', 'odessij plecionką albo rozetnij nożykiem,',
                                                        'drucik przetnij obcinaczkami.']),
         ('3. Wstaw BC547 #3 od góry', ['Płaska strona do transoptorów. Nóżki E i C', 'proste: E w wolne oczko tuż pod przewodem B4,',
                                        'C w oczko obok, w stronę #3. Środkową nóżkę B', 'odegnij do przodu, do oczka nad C (tuż pod',
                                        'nóżką 3 PC817 #3). Korpus ok. 5 mm nad płytką.']),
         ('4. Trzy mostki cyny od spodu', ['1 — B z nóżką 3 PC817 #3', '2 — C ze ścieżką B5 pod nim', '3 — E z lutem przewodu B4',
                                           'Nóżka B ma po bokach luty B4 i B5: tam cyna', 'nie może dotknąć. E z C też się nie stykają.']),
         ('5. Pod światło, potem bateria', ['Obejrzyj spód: cyna tylko tam, gdzie są linie.', 'Włóż baterię i zrób test opisany obok.'])]
for t, ls in STEPS:
    txt(xt, yy, t, 11, 'AB'); yy -= 14
    for s_ in ls: txt(xt + 8, yy, s_, 9.2); yy -= 11.5
    yy -= 7
txt(W - 30, 16, 'Domofon PC255S V1.1 + LYWSD03MMC — moduł widełek, wersja 2 (PC817 + BC547 jak u Miwiego)', 8, 'A', GREY, 'r')
c.showPage()

# ---------------- page 2: top view
v = View(False)
board(v, ('Płytka — widok od GÓRY (strona elementów)', 'Tak wkładasz elementy. Kropka na PC817 = nóżka 1. Kolorowe kółka = tu wlutuj przewód.'))
for name, a, b in RES: resistor(v, name, a, b)
for name, pins in OPTOS: opto(v, name, pins)
diode(v, DIODE[1], DIODE[2])
for name, cx in TRANS: bc547(v, name, cx)
opto(v, CUT[0], CUT[1], ghost=True); xg, yg = v.xy(5.5, 8.5); txt(xg, yg - 14, 'wycięty', 7.5, 'A', col(RED), 'c')
bc547_l(v, *Q3)
xq, yq = v.xy(9.4, 12); txt(xq, yq + 4, 'BC547 #3', 8, 'AB'); txt(xq, yq - 6, 'płaska strona w górę,', 7.5, 'A', GREY)
txt(xq, yq - 15, 'B odgięta do przodu', 7.5, 'A', GREY)
all_tags(v)
xl = X0 + NC * P + 62; y = H - 120
txt(xl, y, 'Części', 12, 'AB'); y -= 17
for s in ['PC817 × 4  (#1, #3, #4, #5)', '220 Ω × 3  (czerw. czerw. brąz)', '  (czwarty, nad #2, jest zbędny)', '2,2 kΩ × 2  (czerw. czerw. czerw.)',
          '1 kΩ × 1  (brąz czarny czerw.)', 'BC547 × 3', 'BYD11J × 1', 'płytka uniwersalna 22 × 16 oczek',
          '(wytnij z płytki 5 × 7 cm)']:
    txt(xl, y, s, 9); y -= 13
y -= 10; txt(xl, y, 'Uwaga na kierunek', 12, 'AB'); y -= 17
for s in ['PC817 #1 leży odwrotnie niż', 'pozostałe: kropka na dole', '(dioda #1 jest po stronie', 'domofonu).',
          '', 'BC547 #1, #2: płaska strona', 'w prawo, E na górze.', 'BC547 #3: płaska strona w górę,',
          'E i C w rzędzie 12, B w górę.', '', 'BYD11J: pasek u góry,', 'bliżej PC817 #1.',
          '', 'Rezystory 220 Ω leżą pionowo', 'nad szyną GND — ich nóżki', 'nie dotykają szyny, bo ona', 'jest od spodu.']:
    txt(xl, y, s, 9); y -= 12
c.showPage()

# ---------------- page 2: bottom view
v = View(True)
board(v, ('Płytka — widok od SPODU (strona lutowania)', 'Płytka odwrócona: róg A jest teraz po prawej. Grube linie = połączenia lutem lub drutem.'))
for name, a, b in RES: resistor(v, name, a, b, ghost=True)
for name, pins in OPTOS: opto(v, name, pins, ghost=True)
diode(v, DIODE[1], DIODE[2], ghost=True)
for name, cx in TRANS: bc547(v, name, cx, ghost=True)
opto(v, CUT[0], CUT[1], ghost=True); bc547_l(v, *Q3, ghost=True)
for n, (clr, label, paths) in NETS.items():
    c.setStrokeColor(col(clr)); c.setLineWidth(7); c.setLineCap(1); c.setLineJoin(1)
    for pth in paths:
        if len(pth) == 1: continue
        pp = c.beginPath(); pp.moveTo(*v.xy(*pth[0]))
        for h in pth[1:]: pp.lineTo(*v.xy(*h))
        c.drawPath(pp, stroke=1, fill=0)
c.setLineCap(0)
for h, n in OWNER.items():
    x, y = v.xy(*h); c.setFillColor(colors.Color(.75, .75, .78)); c.setStrokeColor(col(NETS[n][0])); c.setLineWidth(1.5)
    c.circle(x, y, 4.2, fill=1)
all_tags(v)
# a few net names on long traces
def net_note(h, s, clr, dy=9):
    x, y = v.xy(*h); txt(x, y + dy, s, 8, 'AB', col(clr), 'c')
net_note((14, 0), 'szyna +3V', RED); net_note((14, 2), 'szyna GND', BLK)
net_note((7, 5), 'kolektor', ORG, -16); net_note((16, 5), 'kolektor', ORG, -16)
xl = X0 + NC * P + 62; y = H - 120
txt(xl, y, 'Jak robić ścieżki', 12, 'AB'); y -= 17
for s in ['Krótkie (1 oczko): kropla cyny', 'łącząca dwa sąsiednie pola.', '',
          'Długie: odcięta nóżka rezystora', 'albo goły drut ułożony po', 'polach i przylutowany do',
          'KAŻDEGO pola po drodze.', '', 'Tam, gdzie linia dochodzi do', 'nóżki elementu, nóżkę możesz',
          'po prostu zagiąć wzdłuż linii.', '', 'Szare kółka = lutowane pola.', 'Pola bez kółka zostają puste.',
          '', 'Linia przerywana na środku:', 'tu NIC nie może się stykać', '(rząd 9–10 oczek wolny).', '',
          'Kikuty po wyciętym #2 zostają', 'w swoich polach (B4, B5 i', 'po stronie termometru).']:
    txt(xl, y, s, 9); y -= 12
c.showPage()

# ---------------- page 3: order + test
txt(X0, H - 40, 'Kolejność lutowania i test przed podłączeniem', 19, 'AB')
txt(X0, H - 58, 'Termometr i domofon podłączasz dopiero na końcu, po teście.', 10.5, 'A', GREY)
steps = [
    ('1. Płytka', ['Odlicz 22 × 16 oczek, zaznacz róg A markerem. Nadmiar możesz odciąć później.']),
    ('2. Transoptory', ['Wkładaj według strony 2: #3–#5 kropką w prawo-górę, #1 kropką w lewo-dół. Miejsce #2 zostaje puste.',
                        'Przylutuj po jednej nóżce, sprawdź ułożenie, potem resztę.']),
    ('3. Rezystory', ['3 × 220 Ω pionowo (rzędy 0 → 6) nad #3, #4, #5; nad #2 nic. 2 × 2,2 kΩ obok tranzystorów, 1 kΩ w lewym dolnym rogu.',
                      'Nóżki zostaw dłuższe — po przylutowaniu zaginaj je od spodu jako ścieżki.']),
    ('4. Dioda i tranzystory', ['BYD11J pasek u góry. BC547 #1 i #2 płaska strona w prawo, kolejność od góry: E, B, C.',
                                'BC547 #3 po stronie domofonu: płaska strona w górę, E i C w rzędzie pod przewodem B4, B odgięta do góry.']),
    ('5. Ścieżki od spodu', ['Według strony 2. Najpierw szyny +3V i GND (goły drut przez całą szerokość),',
                             'potem reszta. Na koniec obejrzyj pod światło: między sąsiednimi polami nie może być cyny,',
                             'jeśli na rysunku nie ma tam linii.']),
    ('6. Przewody', ['Kolorowe kółka: +3V, GND, P7, P8, P9 do termometru; GD ×2, B4, B5, C1, C2 do domofonu.',
                     'Na razie przylutuj tylko do płytki — drugie końce zostaw wolne.']),
]
y = H - 92
for t, ls in steps:
    txt(X0, y, t, 11.5, 'AB'); y -= 15
    for s in ls: txt(X0 + 14, y, s, 10); y -= 13
    y -= 6
y -= 4; txt(X0, y, 'Test miernikiem (na biurku, bez domofonu)', 13, 'AB'); y -= 18
tests = [('A', 'Zwarcia zasilania', 'omomierz 2 kΩ: +3V – GND', 'nie 0 (bateria odłączona)'),
         ('B', 'Widełki w spoczynku', 'test diody: B5 – B4, obie strony', '1 (przerwa)'),
         ('C', 'Widełki włączone', 'koszyk 2×AAA na +3V/GND, P9 → +3V; test diody:', 'czerwona B5, czarna B4: ok. 0,6–0,9 V;'),
         ('', '', 'czerwona B5, czarna B4, potem odwrotnie', 'odwrotnie: 1'),
         ('D', 'Otwieranie', 'koszyk jak w C, P7 → +3V; omomierz 2 kΩ: C1 – C2', 'mało, oba kierunki'),
         ('E', 'Dzwonek', 'drugi koszyk 2×AAA: plus na GD 1, minus na GD 2; P8 – GND', 'mało (bez baterii: 1)'),
         ('F', 'Izolacja', 'omomierz 2 MΩ: GND – B4, GND – C1, GND – GD', '1 (przerwa)')]
cx = [X0, X0 + 22, X0 + 170, X0 + 520]
for i, r in enumerate([('', 'Co', 'Jak', 'Ma być')] + tests):
    for j, s in enumerate(r): txt(cx[j], y, s, 10, 'AB' if i == 0 or j == 0 else 'A')
    c.setStrokeColor(colors.Color(.7, .7, .7)); c.setLineWidth(.5); c.line(X0, y - 5, W - 60, y - 5); y -= 18
y -= 6
for s in ['Test C: widełki przewodzą tylko od B5 do B4 (B5 to plus linii). W teście D omomierz „widzi” tranzystor transoptora,',
          'więc wynik zależy od kierunku: w jedną stronę przewodzi jeden transoptor, w drugą drugi. Jeśli gdzieś jest 1, ten PC817 jest odwrotnie.',
          'W teście E zamiana biegunów baterii daje 1 — to też dobrze (wtedy pracuje dioda BYD11J).']:
    txt(X0, y, s, 9.5, 'A', GREY); y -= 13
c.showPage(); c.save()
print('ok', OUT, len(OWNER), 'soldered holes')
