import os
HERE = os.path.dirname(os.path.abspath(__file__))
from PIL import Image
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, NextPageTemplate, SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                Image as RLImage, PageBreak, KeepTogether)
from reportlab.lib.styles import ParagraphStyle

pdfmetrics.registerFont(TTFont('Arial', '/System/Library/Fonts/Supplemental/Arial.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Bold', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily('Arial', normal='Arial', bold='Arial-Bold', italic='Arial', boldItalic='Arial-Bold')

src = Image.open(os.path.join(HERE, 'pomiary-pc255.jpg'))
src.crop((0, 0, 1125, 2000)).save('pdf_top.jpg', quality=90)
src.crop((1155, 0, src.width, 2000)).save('pdf_bot.jpg', quality=90)

PURPLE = colors.Color(140/255, 40/255, 200/255); BLUE = colors.Color(20/255, 90/255, 230/255)
ORANGE = colors.Color(235/255, 110/255, 0); GREY = colors.Color(.93, .93, .93)
H1 = ParagraphStyle('h1', fontName='Arial-Bold', fontSize=17, leading=21, spaceAfter=2)
H2 = ParagraphStyle('h2', fontName='Arial-Bold', fontSize=12.5, leading=16, spaceBefore=8, spaceAfter=3)
N = ParagraphStyle('n', fontName='Arial', fontSize=9.5, leading=12.5)
S = ParagraphStyle('s', fontName='Arial', fontSize=8.5, leading=10.5, textColor=colors.Color(.15, .15, .15))
C = ParagraphStyle('c', fontName='Arial', fontSize=8.5, leading=10.5)
CB = ParagraphStyle('cb', fontName='Arial-Bold', fontSize=8.5, leading=10.5)
P = lambda t, s=N: Paragraph(t, s)

def grid(data, widths, hdr_color, row_h=10*mm):
    # thin colour band on top (prints fine), plain black-on-white header row
    data = [[P(c, CB) if i == 0 or j == 0 else (P(c, C) if isinstance(c, str) else c)
             for j, c in enumerate(r)] for i, r in enumerate(data)]
    data = [[''] * len(data[0])] + data
    t = Table(data, colWidths=widths, rowHeights=[2.2*mm, None] + [row_h] * (len(data) - 2))
    t.setStyle(TableStyle([
        ('SPAN', (0, 0), (-1, 0)), ('BACKGROUND', (0, 0), (-1, 0), hdr_color),
        ('GRID', (0, 1), (-1, -1), .6, colors.grey),
        ('LINEBELOW', (0, 1), (-1, 1), 1.4, colors.black),
        ('BOX', (0, 0), (-1, -1), 1, hdr_color),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, 0), 0), ('BOTTOMPADDING', (0, 0), (-1, 0), 0),
        ('LEFTPADDING', (0, 0), (-1, -1), 4), ('RIGHTPADDING', (0, 0), (-1, -1), 4)]))
    return t

def footer(c, d):
    c.setFont('Arial', 7.5); c.setFillColor(colors.grey)
    c.drawString(14*mm, 9*mm, 'Domofon Proel PC255S V1.1 + LYWSD03MMC (ZigbeeTLc) — karta pomiarów')
    c.drawRightString(A4[0] - 14*mm, 9*mm, f'str. {d.page}')

LA = landscape(A4)
doc = BaseDocTemplate(os.path.join(HERE, 'pomiary-pc255.pdf'), pagesize=A4,
                      title='Domofon PC255 – karta pomiarów', author='')
def fland(c, d):
    c.setPageSize(LA); c.setFont('Arial', 7.5); c.setFillColor(colors.grey)
    c.drawString(12*mm, 7*mm, 'Domofon Proel PC255S V1.1 + LYWSD03MMC (ZigbeeTLc) — karta pomiarów')
    c.drawRightString(LA[0] - 12*mm, 7*mm, f'str. {d.page}')
def fport(c, d):
    c.setPageSize(A4); footer(c, d)
doc.addPageTemplates([
    PageTemplate('land', [Frame(10*mm, 11*mm, LA[0] - 20*mm, LA[1] - 19*mm, 0, 0, 0, 0)], onPage=fland, pagesize=LA),
    PageTemplate('port', [Frame(14*mm, 15*mm, A4[0] - 28*mm, A4[1] - 27*mm, 0, 0, 0, 0)], onPage=fport, pagesize=A4)])
W = A4[0] - 28*mm
WL = LA[0] - 20*mm
st = [P('Domofon PC255S V1.1 — gdzie mierzyć', H1)]
gap = 5*mm; h = min((WL - gap) / (1125/2000 + 1500/2000), LA[1] - 19*mm - 22*mm)
st.append(Table([[RLImage('pdf_top.jpg', width=h*1125/2000, height=h), '',
                  RLImage('pdf_bot.jpg', width=h*1500/2000, height=h)]],
                colWidths=[h*1125/2000, gap, h*1500/2000],
                style=[('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0)]))
st.append(P('Lewo: wierzch płytki. Prawo: spód (lustrzane odbicie — widełki są po prawej). '
            'Luty SW1 na spodzie (C1, C2) są wskazane z prawdopodobieństwem, sprawdzenie w punkcie C.', S))
st += [NextPageTemplate('port'), PageBreak()]
yn = 'TAK / NIE'
def bullets(items):
    for t in items: st.append(P('• ' + t, N))
def note(t): st.append(P(t, S))
SEC0 = ParagraphStyle('sec', fontName='Arial-Bold', fontSize=15, leading=19)
def SECT(text):
    return Table([[Paragraph(text, SEC0)]], colWidths=[W],
                 style=[('LINEABOVE', (0, 0), (-1, 0), 2.5, colors.black),
                        ('LINEBELOW', (0, 0), (-1, 0), 2.5, colors.black),
                        ('LEFTPADDING', (0, 0), (-1, -1), 0), ('TOPPADDING', (0, 0), (-1, -1), 4),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 5)])

# ---------- page 2: part 1, alone
st += [P('Domofon PC255S V1.1 — karta pomiarów', H1),
       P('Data: ______________ &nbsp;&nbsp;&nbsp; Miernik: ______________________', N), Spacer(1, 2*mm)]
st += [P('Zawsze', H2)]
bullets(['Napięcia mierz na zakresie <b>20 V</b> (nie 200 mV). Miernik: <b>V=</b> to napięcie stałe (DC), <b>V~</b> to zmienne (AC). Przy każdym wyniku zapisz, '
         'na którym punkcie była <b>czerwona</b> sonda i czy miernik pokazał minus.',
         '<b>U+ / U−</b> (śruby): nie odkręcać, niczego tam nie zwierać — to linia całego budynku.',
         'Niczego nie zwieraj w części 1. Zwieranie dopiero w części 2, punkt D.'])
st += [Spacer(1, 3*mm), SECT('CZĘŚĆ 1 — sam, bez dzwonienia'), Spacer(1, 1*mm)]

st += [P('<font color="#8c28c8">A</font> — GD (dwa otworki przy sprężynie widełek, sondy od góry), słuchawka leży', H2)]
st.append(grid([['GD w spoczynku', 'V=', 'V~', 'Czerwona sonda na', 'Uwagi'],
                ['Cisza', '', '', '', '']],
               [44*mm, 24*mm, 24*mm, 30*mm, W - 122*mm], PURPLE))

st += [P('<font color="#145ae6">B</font> — widełki (spód, 6 dużych lutów B1–B6), V=', H2)]
note('Szukamy pary, na której jest napięcie przy leżącej słuchawce, a po podniesieniu spada do ~0 V. '
     '„Podniesiona” = wciśnij/zwolnij trzpień widełek palcem albo podnieś słuchawkę.')
st.append(grid([['Para', 'Słuchawka leży V=', 'Podniesiona V=', 'Czerwona sonda na', 'Uwagi'],
                ['B1–B2'] + [''] * 4, ['B2–B3'] + [''] * 4, ['B1–B3'] + [''] * 4,
                ['B4–B5'] + [''] * 4, ['B5–B6'] + [''] * 4, ['B4–B6'] + [''] * 4],
               [20*mm, 34*mm, 34*mm, 34*mm, W - 122*mm], BLUE, row_h=9*mm))
st.append(Spacer(1, 2*mm))
st.append(P('<b>Para do zwierania</b> (spada do 0 V po podniesieniu): ______________ &nbsp; '
            'druga kolumna też się przełącza? TAK / NIE', N))

st += [P('<font color="#eb6e00">C</font> — SW1, przycisk otwierania (spód, po przekątnej C1–C2), V=', H2)]
note('Bez rozmowy na SW1 może nie być napięcia — wtedy wpisz 0 i sprawdzimy w części 2. '
     'Wciśnięcie SW1 przy podniesionej słuchawce może otworzyć drzwi na dole — to nic złego.')
st.append(grid([['Sytuacja', 'V=', 'Czerwona sonda na', 'Uwagi'],
                ['Słuchawka leży', '', '', ''],
                ['Słuchawka podniesiona (bez rozmowy)', '', '', ''],
                ['Podniesiona + SW1 wciśnięty', '', '', '']],
               [62*mm, 26*mm, 32*mm, W - 120*mm], ORANGE, row_h=9*mm))
st.append(PageBreak())

# ---------- page 3: part 2, helper downstairs
st += [SECT('CZĘŚĆ 2 — z osobą na dole'), Spacer(1, 1*mm)]
note('Najlepiej być z nią na telefonie (głośnomówiący), żeby mówić „dzwoń” / „stop”. '
     'Każde dzwonienie niech trwa co najmniej 10 s.')
st += [P('Scenariusz dla osoby na dole', H2)]
scen = [['#', 'Osoba na dole robi', 'Ty mierzysz', 'Zrobione'],
        ['1', 'Dzwoni na nasz numer', 'A: GD, V~ i V=', ''],
        ['2', 'Dzwoni', 'B: B4–B5 i B1–B2, V= i V~ (20 V)', ''],
        ['3', 'Dzwoni, Ty odbierasz, rozmawiacie', 'C: SW1 w rozmowie; potem wciśnij SW1', ''],
        ['4', 'Dzwoni, Ty NIE podnosisz słuchawki', 'D: ręczna symulacja (zwarcie + kliki)', ''],
        ['5', 'Otwiera drzwi naszym kodem', 'A: GD — czy pisk coś pokazuje', '']]
st.append(grid(scen, [8*mm, 62*mm, 82*mm, W - 152*mm], colors.Color(.3, .3, .3), row_h=8*mm))

st += [P('<font color="#8c28c8">A</font> — GD, słuchawka leży (kroki 1 i 5)', H2)]
st.append(grid([['Sytuacja', 'V=', 'V~', 'Czerwona sonda na', 'Uwagi'],
                ['Dzwonienie', '', '', '', ''],
                ['Pisk po otwarciu kodem', '', '', '', '']],
               [44*mm, 24*mm, 24*mm, 30*mm, W - 122*mm], PURPLE, row_h=9*mm))
note('Tani miernik może zaniżać V~ dla tonu dzwonka — wystarczy rząd wielkości.')

st += [P('<font color="#145ae6">B</font> — widełki podczas dzwonienia, słuchawka leży (krok 2)', H2)]
st.append(grid([['Para', 'V=', 'V~', 'Czerwona sonda na', 'Uwagi'],
                ['B4–B5 (prawa)', '', '', '', ''],
                ['B1–B2 (lewa)', '', '', '', '']],
               [44*mm, 24*mm, 24*mm, 30*mm, W - 122*mm], BLUE, row_h=9*mm))

st += [P('<font color="#eb6e00">C</font> — SW1 w rozmowie (krok 3), C1–C2', H2)]
st.append(grid([['Sytuacja', 'V=', 'Czerwona sonda na', 'Uwagi'],
                ['Rozmowa', '', '', ''],
                ['Rozmowa + SW1 wciśnięty (ma być 0 V)', '', '', ''],
                ['Prąd mA przez C1–C2 (opcjonalnie; otwiera drzwi)', '', '', '']],
               [62*mm, 26*mm, 32*mm, W - 120*mm], ORANGE, row_h=9*mm))
note('Jeśli przy wciśniętym SW1 napięcie nie spada do 0 V, to nie są luty SW1 — zanotuj i daj znać.')
st.append(PageBreak())

# ---------- page 4: simulation + notes
st += [P('D — ręczna symulacja (krok 4; to samo zrobi sterownik)', H2)]
note('Słuchawka leży, osoba na dole dzwoni. Przewodem z krokodylkami zwierasz B4–B5 (styk „podniesiona”, B5 = wspólny), '
     'klikasz SW1 kilka razy, rozłączasz przewód. Jeśli samo B4–B5 nie wystarczy, dołóż drugi przewód na B1–B2. '
     'Nie zwieraj niczego innego (B5–B6 i B2–B3 zostają, jak są).')
st.append(grid([['Krok', 'Wynik', 'Uwagi'],
                ['Zwarte B4–B5: dzwonienie ucichło?', yn, ''],
                ['Osoba na dole słyszy Ciebie / Ty ją?', yn, ''],
                ['Ile kliknięć SW1 do otwarcia', '', ''],
                ['Drzwi się otworzyły?', yn, ''],
                ['Jeśli nie: zwarte B4–B5 i B1–B2 naraz — działa?', yn, ''],
                ['Po rozłączeniu przewodu domofon wrócił do spoczynku?', yn, '']],
               [80*mm, 28*mm, W - 108*mm], colors.Color(.3, .3, .3), row_h=10*mm))
st += [P('Notatki', H2)]
st.append(Table([[''] for _ in range(12)], colWidths=[W], rowHeights=[9*mm] * 12,
                style=[('LINEBELOW', (0, 0), (-1, -1), .5, colors.grey)]))
doc.build(st)
