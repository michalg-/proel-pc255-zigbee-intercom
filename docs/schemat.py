import os
HERE = os.path.dirname(os.path.abspath(__file__))
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

pdfmetrics.registerFont(TTFont('A', '/System/Library/Fonts/Supplemental/Arial.ttf'))
pdfmetrics.registerFont(TTFont('AB', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'))
W, H = landscape(A4)
OUT = os.path.join(HERE, 'schemat-montazu.pdf')
c = canvas.Canvas(OUT, pagesize=(W, H)); c.setTitle('Domofon PC255 – schemat montażu'); c.setAuthor('')

RED = colors.Color(.85, .1, .1); BLK = colors.black; BLUE = colors.Color(.1, .3, .85)
ORG = colors.Color(.85, .45, 0); GRN = colors.Color(0, .5, .2); TEAL = colors.Color(.45, .2, .6)
GREY = colors.Color(.45, .45, .45)

def txt(x, y, s, size=10, font='A', col=BLK, anchor='l'):
    c.setFont(font, size); c.setFillColor(col)
    {'l': c.drawString, 'r': c.drawRightString, 'c': c.drawCentredString}[anchor](x, y, s)

def wire(pts, col, w=2.2):
    c.setStrokeColor(col); c.setLineWidth(w); p = c.beginPath(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    c.drawPath(p, stroke=1, fill=0)

def hop_h(x1, x2, y, xc, col):  # horizontal wire jumping over a vertical one at xc
    wire([(x1, y), (xc - 7, y)], col); wire([(xc + 7, y), (x2, y)], col)
    c.setStrokeColor(col); c.setLineWidth(2.2); c.arc(xc - 7, y - 7, xc + 7, y + 7, 0, 180)

def dot(x, y, col=BLK):
    c.setFillColor(col); c.setStrokeColor(col); c.circle(x, y, 3.6, stroke=0, fill=1)

def term(x, y, label, sub='', side='r', col=BLK):
    c.setStrokeColor(col); c.setFillColor(colors.white); c.setLineWidth(2.5); c.circle(x, y, 7, fill=1)
    if side == 'r':
        txt(x + 13, y - 1, label, 13, 'AB', col); sub and txt(x + 13, y - 14, sub, 8.5, 'A', GREY)
    else:
        txt(x - 13, y - 1, label, 13, 'AB', col, 'r'); sub and txt(x - 13, y - 14, sub, 8.5, 'A', GREY, 'r')

BANDS = {'1 kΩ': [(.55, .27, .07), (0, 0, 0), (.85, .1, .1)], '220 Ω': [(.85, .1, .1), (.85, .1, .1), (.55, .27, .07)],
         '2,2 kΩ': [(.85, .1, .1), (.85, .1, .1), (.85, .1, .1)]}
def res_h(x1, x2, y, val, show=True):
    c.setFillColor(colors.Color(.93, .86, .7)); c.setStrokeColor(BLK); c.setLineWidth(1)
    c.roundRect(x1, y - 7, x2 - x1, 14, 4, fill=1)
    for i, b in enumerate(BANDS[val] + [(.8, .65, .1)]):
        c.setFillColor(colors.Color(*b)); bx = x1 + 9 + i * 9 + (8 if i == 3 else 0)
        c.rect(bx, y - 7, 4.5, 14, stroke=0, fill=1)
    show and txt((x1 + x2) / 2, y + 11, val, 10, 'AB', BLK, 'c')

def diode_v(x, ya, yk, label):  # anode bottom (ya), cathode top (yk)
    wire([(x, ya), (x, yk)], BLK, 1.5)
    top, bot = yk - 6, ya + 6
    c.setFillColor(colors.Color(.75, .75, .75)); c.setStrokeColor(BLK); c.setLineWidth(1)
    c.rect(x - 5, bot, 10, top - bot, fill=1)
    c.setFillColor(BLK); c.rect(x - 5, top - 5, 10, 5, stroke=0, fill=1)
    for i, s in enumerate(label): txt(x - 12, (ya + yk) / 2 + 6 - i * 11, s, 8.5, 'A', BLK, 'r')

def opto(x, y, name):  # 80x80 body, LED pins left, transistor pins right
    c.setFillColor(colors.Color(.15, .15, .15)); c.setStrokeColor(BLK); c.roundRect(x, y, 80, 80, 3, fill=1)
    c.setFillColor(colors.white); c.circle(x + 11, y + 69, 4.5, fill=1, stroke=0)
    for py in (60, 20):
        c.setFillColor(colors.Color(.7, .7, .7)); c.rect(x - 14, y + py - 3, 14, 6, fill=1, stroke=0)
        c.rect(x + 80, y + py - 3, 14, 6, fill=1, stroke=0)
    txt(x + 5, y + 52, '1 +', 9, 'AB', colors.white); txt(x + 5, y + 16, '2 −', 9, 'AB', colors.white)
    txt(x + 75, y + 56, '4 C', 9, 'AB', colors.white, 'r'); txt(x + 75, y + 16, '3 E', 9, 'AB', colors.white, 'r')
    txt(x + 40, y - 14, name, 10, 'AB', BLK, 'c')
    return {1: (x - 14, y + 60), 2: (x - 14, y + 20), 4: (x + 94, y + 60), 3: (x + 94, y + 20)}

def bc547(x, y, name):  # front view (flat side), legs C B E at x+10, x+30, x+50, tips at y-30
    c.setFillColor(colors.Color(.15, .15, .15)); c.setStrokeColor(BLK)
    p = c.beginPath(); p.moveTo(x, y); p.lineTo(x + 60, y); p.lineTo(x + 60, y + 30)
    p.curveTo(x + 60, y + 45, x, y + 45, x, y + 30); p.close(); c.drawPath(p, fill=1)
    txt(x + 30, y + 14, 'BC547', 8.5, 'AB', colors.white, 'c')
    for i, l in enumerate('CBE'):
        lx = x + 10 + i * 20; c.setStrokeColor(colors.Color(.6, .6, .6)); c.setLineWidth(2.5); c.line(lx, y, lx, y - 30)
        txt(lx + 4, y - 14, l, 9, 'AB', BLK)
    txt(x + 30, y + 50, name, 9, 'A', GREY, 'c')
    return {'C': (x + 10, y - 30), 'B': (x + 30, y - 30), 'E': (x + 50, y - 30)}

def header(title, sub):
    txt(30, H - 40, title, 20, 'AB'); txt(30, H - 58, sub, 10.5, 'A', GREY)
    txt(W - 30, 18, 'Domofon Proel PC255S V1.1 + LYWSD03MMC (ZigbeeTLc) — schemat montażu', 8, 'A', GREY, 'r')

def sides(xsplit, left, right, gaps):
    txt(xsplit - 20, H - 95, left, 14, 'AB', BLK, 'r'); txt(xsplit + 20, H - 95, right, 14, 'AB', BLK)
    c.setStrokeColor(GREY); c.setLineWidth(1.2); c.setDash(6, 4)
    y = 40
    for g0, g1 in gaps + [(H - 85, H - 85)]:
        c.line(xsplit, y, xsplit, g0); y = g1
    c.setDash()

def notes(x, y, lines, size=10):
    for i, s in enumerate(lines): txt(x, y - i * (size + 4), s, size)

# ---------------- page 1: overview
header('Schemat montażu — przegląd', 'Trzy moduły: dzwonek, widełki, otwieranie. Na każdy jest osobna strona.')
txt(30, H - 100, 'Co z czym się łączy', 14, 'AB')
rows = [('Moduł', 'Strona domofonu', 'Strona termometru', 'Części'),
        ('1. Dzwonek', 'GD (2 otworki)', 'P8, GND', 'PC817 ×1, 1 kΩ, BYD11J'),
        ('2. Widełki', 'B4 (−), B5 (+)', 'P9, +3V, GND', 'PC817 ×1, 220 Ω, BC547 ×2, 2,2 kΩ'),
        ('3. Otwieranie', 'C1, C2 (SW1)', 'P7, +3V, GND', 'PC817 ×2, 220 Ω ×2, BC547, 2,2 kΩ')]
cx = [30, 140, 270, 400]; y = H - 125
for i, r in enumerate(rows):
    for j, s in enumerate(r): txt(cx[j], y, s, 10.5, 'AB' if i == 0 or j == 0 else 'A')
    c.setStrokeColor(colors.Color(.7, .7, .7)); c.setLineWidth(.6); c.line(30, y - 6, 620, y - 6); y -= 22
notes(30, y - 8, ['+3V = plus baterii termometru (czerwony przewód koszyka 2×AAA).',
                  'GND = minus baterii termometru (czarny przewód koszyka).',
                  'P7, P8, P9 = pady opisane na płytce termometru.',
                  'Gdzie są GD, B4, B5, C1, C2 na płytce domofonu — ostatnia strona.',
                  'Lutuj przy wyjętej baterii termometru. Nie lutuj niczego do śrub U+ / U−.'], 10)

txt(30, 265, 'Jak rozpoznać nóżki', 14, 'AB')
pins = opto(60, 120, 'PC817 — widok z góry')
txt(60, 212, 'kropka = nóżka 1', 9, 'A', GREY)
notes(170, 190, ['1 + : anoda diody (LED)', '2 − : katoda diody', '3 E : emiter', '4 C : kolektor',
                 'Kropka zawsze w lewym górnym rogu —', 'tak są narysowane na wszystkich stronach.'], 9.5)
bc547(390, 150, '')
notes(470, 190, ['BC547: płaska strona z napisem', 'do Ciebie, nóżki w dół:', 'C — kolektor (lewa)', 'B — baza (środek)', 'E — emiter (prawa)'], 9.5)
c.setFillColor(colors.Color(.75, .75, .75)); c.rect(640, 200, 50, 14, fill=1, stroke=1); c.setFillColor(BLK); c.rect(678, 200, 8, 14, fill=1, stroke=0)
notes(700, 203, ['BYD11J: pasek = katoda'], 9.5)
txt(640, 165, 'Rezystory (paski):', 9.5, 'AB')
for i, (v, s) in enumerate([('1 kΩ', 'brąz, czarny, czerwony, złoty'), ('220 Ω', 'czerw., czerw., brąz, złoty'),
                            ('2,2 kΩ', 'czerw., czerw., czerw., złoty')]):
    res_h(640, 690, 140 - i * 24, v, False)
    txt(697, 136 - i * 24, v + ': ' + s, 9, 'A')
c.showPage()

# ---------------- page 2: ring
header('Moduł 1 — wykrywanie dzwonka', 'Gdy domofon dzwoni, transoptor zwiera P8 do GND, a termometr wysyła „dzwonek” do HA.')
sides(420, 'DOMOFON', 'TERMOMETR', [(290, 395)])
p = opto(380, 300, 'PC817 #1')
term(90, 360, 'GD', 'otworek 1', 'l', GRN); term(90, 230, 'GD', 'otworek 2', 'l', GRN)
wire([(97, 360), (150, 360)], GRN); res_h(150, 230, 360, '1 kΩ'); wire([(230, 360), p[1]], GRN); dot(300, 360, GRN)
wire([p[2], (300, 320), (300, 230), (97, 230)], TEAL); dot(300, 320, TEAL)
diode_v(300, 320, 360, ['BYD11J', 'pasek u góry', '(do rezystora)'])
wire([p[4], (650, 360)], BLUE); term(657, 360, 'P8', 'pad termometru', 'r', BLUE)
wire([p[3], (560, 320), (560, 230), (650, 230)], BLK); term(657, 230, 'GND', 'minus baterii', 'r', BLK)
notes(60, 160, ['• Otworki GD można podłączyć w dowolnej kolejności.',
                '• Dioda BYD11J jest wpięta „odwrotnie” do diody w transoptorze: pasek (katoda) do nóżki 1.',
                '   Chroni transoptor przed ujemną połówką sygnału dzwonka.',
                '• Transoptor oddziela domofon od termometru — po obu stronach przerywanej linii nic się nie styka.'], 10.5)
c.showPage()

# ---------------- pages 3, 4: hook / key
def drive_module(title, sub, gpio, ta, tb, ta_sub, tb_sub, n1, n2, nb, extra):
    header(title, sub)
    sides(370, 'TERMOMETR', 'DOMOFON', [(215, 305), (375, 465)])
    A = opto(330, 380, n1); B = opto(330, 220, n2)
    term(120, 520, '+3V', 'plus baterii', 'l', RED)
    wire([(127, 520), (200, 520), (200, 280)], RED); dot(200, 440, RED)
    wire([(200, 440), (225, 440)], RED); res_h(225, 285, 440, '220 Ω'); wire([(285, 440), A[1]], RED)
    wire([(200, 280), (225, 280)], RED); res_h(225, 285, 280, '220 Ω')
    hop_h(285, B[1][0], 280, 300, RED)
    Q = bc547(230, 120, nb)
    wire([A[2], (300, 400), (300, 190), (215, 190), (215, 75), (Q['C'][0], 75), Q['C']], ORG)
    wire([B[2], (300, 240)], ORG); dot(300, 240, ORG)
    term(120, 60, gpio, 'pad termometru', 'l', BLUE)
    wire([(127, 60), (140, 60)], BLUE); res_h(140, 195, 60, '2,2 kΩ'); wire([(195, 60), (Q['B'][0], 60), Q['B']], BLUE)
    term(120, 30, 'GND', 'minus baterii', 'l', BLK)
    wire([(127, 30), (Q['E'][0], 30), Q['E']], BLK)
    wire([A[4], (560, 440)], GRN); wire([B[3], (560, 240), (560, 440), (700, 440)], GRN); dot(560, 440, GRN)
    wire([A[3], (480, 400), (480, 280)], TEAL); wire([B[4], (480, 280), (480, 180), (700, 180)], TEAL); dot(480, 280, TEAL)
    term(707, 440, ta, ta_sub, 'r', GRN); term(707, 180, tb, tb_sub, 'r', TEAL)
    txt(193, 262, 'łuk = przewody się krzyżują,', 8, 'A', GREY, 'r'); txt(193, 252, 'ale NIE łączą', 8, 'A', GREY, 'r')
    notes(400, 125, ['• Wyjścia dwóch transoptorów są połączone odwrotnie (C jednego z E drugiego),',
                     '   więc styki przewodzą w obie strony — polaryzacja domofonu jest obojętna.',
                     f'• {ta} i {tb} można zamienić miejscami — układ jest symetryczny.',
                     '• Diody obu transoptorów świecą naraz, gdy BC547 jest włączony.'] + extra, 9.5)
    c.showPage()


def hook_module():
    """Rev. 2: one PC817 drives BC547 #3 on the intercom side (Darlington, as in the Miwi design)."""
    header('Moduł 2 — widełki (podniesienie słuchawki), wersja 2',
           'Termometr ustawia P9 = 1 → BC547 #1 zapala diodę → PC817 #3 otwiera BC547 #3 → B5–B4 zwarte jak podniesiona słuchawka.')
    sides(370, 'TERMOMETR', 'DOMOFON', [(295, 385)])
    A = opto(330, 300, 'PC817 #3')
    term(120, 440, '+3V', 'plus baterii', 'l', RED)
    wire([(127, 440), (200, 440), (200, 360), (225, 360)], RED); res_h(225, 285, 360, '220 Ω'); wire([(285, 360), A[1]], RED)
    Q = bc547(230, 150, 'BC547 #1')
    wire([A[2], (300, 320), (300, 220), (215, 220), (215, 105), (Q['C'][0], 105), Q['C']], ORG)
    term(120, 70, 'P9', 'pad termometru', 'l', BLUE)
    wire([(127, 70), (140, 70)], BLUE); res_h(140, 195, 70, '2,2 kΩ'); wire([(195, 70), (Q['B'][0], 70), Q['B']], BLUE)
    term(120, 40, 'GND', 'minus baterii', 'l', BLK)
    wire([(127, 40), (Q['E'][0], 40), Q['E']], BLK)
    T = bc547(560, 250, 'BC547 #3')
    wire([A[4], (700, 360)], GRN); dot(520, 360, GRN)
    wire([(520, 360), (520, 195), (T['C'][0], 195), T['C']], GRN)
    wire([A[3], (480, 320), (480, 175), (T['B'][0], 175), T['B']], TEAL)
    BRN = colors.Color(.55, .33, .1)
    wire([T['E'], (T['E'][0], 140), (700, 140)], BRN)
    term(707, 360, 'B5', 'lut widełek (środkowy), PLUS', 'r', GRN); term(707, 140, 'B4', 'lut widełek, minus', 'r', BRN)
    txt(474, 250, 'emiter PC817 #3', 8.5, 'A', TEAL, 'r'); txt(474, 239, '→ baza BC547 #3', 8.5, 'A', TEAL, 'r')
    notes(400, 105, ['• Jak u Miwiego: transoptor tylko otwiera BC547 #3, a prąd linii płynie przez BC547 #3.',
                     '   Sam transoptor przepuszczał za mało prądu i centrala nie widziała podniesienia.',
                     '• Kierunek ma znaczenie: B5 to plus linii (z prześledzenia płytki: tantal C105, zasilanie linii).',
                     '   Gdyby przy dzwonku na B5 był minus względem B4, zamień przewody B4 i B5 na module.',
                     '• Izolacja zostaje: BC547 #3 jest cały po stronie domofonu, termometr tylko zapala diodę.',
                     '• Słuchawka nadal działa normalnie — moduł tylko dodaje równoległe zwarcie.'], 9.5)
    c.showPage()

hook_module()
drive_module('Moduł 3 — otwieranie (przycisk SW1)',
             'Termometr klika P7 → BC547 zapala diody → transoptory zwierają C1–C2, jak wciśnięty SW1.',
             'P7', 'C1', 'C2', 'nóżka SW1 (spód)', 'nóżka SW1 (po przekątnej)', 'PC817 #4', 'PC817 #5', 'BC547 #2',
             ['• Przycisk SW1 nadal działa ręcznie.'])

# ---------------- page 5: where on the PC255
header('Gdzie są punkty na płytce domofonu', 'Zdjęcie z karty pomiarów. Na spodzie: B4/B5 = prawa kolumna lutów widełek, C1/C2 = przekątna SW1.')
img = ImageReader(os.path.join(HERE, 'pomiary-pc255.jpg')); iw, ih = img.getSize()
h = H - 110; w = h * iw / ih
if w > W - 60: w = W - 60; h = w * ih / iw
c.drawImage(img, (W - w) / 2, 35, w, h)
c.showPage(); c.save()
