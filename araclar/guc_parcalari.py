"""Güç parçaları (AF123-6, LRS-50-24, KOM.KNN.03.000046) üreticisi — ÖRNEK.
Kullanım: python3 araclar/guc_parcalari.py <cikis_klasoru>
Repo kökündeki kütüphanenin ilk 32 girdisini ve katalogun ilk 5 sayfasını koruyup güç sayfalarını yeniden üretir.
"""
from pathlib import Path
import json, copy, sys
import xml.etree.ElementTree as E
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ortak import *

current = Path(__file__).resolve().parent.parent
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)

SW = 'https://www.karakoyelektronik.com/urun/af123-6'
PS = 'https://www.meanwell.com/Upload/PDF/LRS-50/LRS-50-SPEC.PDF'
INLET = 'https://www.motorobit.com/uclu-erkek-power-soketi-sigorta-yuvali'
POWER = ('AC/L', 'AC/N', 'FG', '−V', '+V')
ROCKER = ('A1', 'A2', 'A3', 'B1', 'B2', 'B3')
INLET_FRONT = ('L', 'PE', 'N')
INLET_REAR = ('N', 'PE', 'F')

# ---------- Jinghan AF123-6 (6 px/mm) ----------
CX = 158
COLS = (CX-33, CX, CX+33)          # columns 1,2,3 seen from the terminal side
ROWS = (65-19.5, 65+19.5)          # rows A, B

def rocker(d, view):
    if view == 0:   # panel face; terminals behind are mirrored left-right
        d.rect(95, 26, 126, 90, LIGHT, extra='rounded=1;arcSize=10;')
        d.rect(105, 36, 106, 70, '#ffffff', extra='rounded=1;arcSize=8;')
        d.path([(109, 40), (207, 40), (207, 102), (109, 102)], LIGHT, True)
        for x, mark in ((116, 'I'), (158, 'O'), (200, 'II')):
            d.label(x-10, 61, 20, 20, mark, 15, bold=True)
        for r, row in enumerate('AB'):
            y = ROWS[r]+6
            for c, x in enumerate(COLS):
                key = f'{row}{3-c}'
                drect(d, x-9, y-2.5, 18, 5)
                py = 13 if r == 0 else 133
                d.label(x+7, py-7, 24, 14, key, 10, 'left')
                lead(d, key, (x, y+(-2.5 if r == 0 else 2.5)), (x, py), 'north' if r == 0 else 'south', dashed=True)
        d.label(40, 148, 236, 14, 'Kesikli: arkadaki terminaller (önden bakış)', 9, color=GRAY)
    elif view == 1:  # long side seen from row A; column 1 on the left (8 px/mm)
        FC = (CX-44, CX, CX+44)
        d.path([(100, 36), (110, 25), (158, 20), (206, 25), (216, 36)], LIGHT, True)
        d.label(80, 6, 30, 14, 'II', 10, bold=True, color=GRAY)
        d.label(206, 6, 30, 14, 'I', 10, bold=True, color=GRAY)
        d.rect(74, 36, 168, 16, LIGHT, extra='rounded=1;arcSize=20;')
        d.rect(82, 52, 152, 70, LIGHT)
        for x, k in ((82, -1), (234, 1)):
            d.path([(x, 58), (x+6*k, 65), (x+6*k, 100), (x, 108)], LIGHT, True)
        for i, x in enumerate(FC):
            tab(d, x, 122, 16, 34)
            lead(d, f'A{i+1}', (x-4, 156), (x-11, 182), 'south')
            lead(d, f'B{i+1}', (x+4, 156), (x+11, 182), 'south', dashed=True)
            d.label(x-23, 190, 24, 13, f'A{i+1}', 9)
            d.label(x-1, 190, 24, 13, f'B{i+1}', 9, color=GRAY)
        d.label(40, 206, 236, 14, 'Düz: ön sıra (A) · kesikli: arka sıra (B)', 9, color=GRAY)
    elif view == 2:  # short end seen from the "I" end (column 3); row A on the left
        d.path([(124, 36), (126, 26), (190, 26), (192, 36)], LIGHT, True)
        d.rect(113, 36, 90, 14, LIGHT, extra='rounded=1;arcSize=20;')
        d.rect(119, 50, 78, 66, LIGHT)
        d.path([(142, 54), (174, 54), (174, 104), (170, 110), (146, 110), (142, 104)], '#ffffff', True)
        for y in (62, 68, 74, 80):
            line(d, (147, y), (169, y))
        xa, xb = CX-19.5, CX+19.5
        tab(d, xa, 116, 6, 32, False); tab(d, xb, 116, 6, 32, False)
        d.label(103, 6, 110, 14, 'I tarafından', 9, color=GRAY)
        for x, row, shift in ((xa, 'A', -16), (xb, 'B', 16)):
            for k, n in enumerate((3, 2, 1)):
                px = x+shift+(k-1)*16
                key = f'{row}{n}'
                lead(d, key, (x, 148), (px, 180), 'south', dashed=(k > 0))
                d.label(px-11, 188, 22, 13, key, 9, color=INK if k == 0 else GRAY)
        d.label(40, 206, 236, 14, 'Düz: en yakın uç (3) · kesikli: arkadakiler', 9, color=GRAY)
    else:  # terminal side; columns 1-3 left to right
        d.rect(95, 26, 126, 90, LIGHT, extra='rounded=1;arcSize=10;')
        d.rect(101, 32.6, 114, 76.8, '#ffffff')
        for x in (97, 215):
            d.rect(x, 54, 4, 34, LIGHT)
        d.label(46, 64, 46, 14, 'II tarafı', 9, 'right', color=GRAY)
        d.label(224, 64, 46, 14, 'I tarafı', 9, 'left', color=GRAY)
        for r, row in enumerate('AB'):
            y = ROWS[r]+6
            for c, x in enumerate(COLS):
                key = f'{row}{c+1}'
                d.rect(x-12, y-9, 24, 18, LIGHT)
                d.rect(x-9, y-2.5, 18, 5, METAL)
                py = 13 if r == 0 else 133
                d.label(x+7, py-7, 24, 14, key, 10, 'left', bold=(c == 1))
                lead(d, key, (x, y+(-2.5 if r == 0 else 2.5)), (x, py), 'north' if r == 0 else 'south')
        d.label(40, 148, 236, 14, 'Terminal tarafından bakış · ortak uçlar: A2, B2', 9, color=GRAY)

def rocker_symbol(d):
    d.rect(60, 18, 196, 202, LIGHT)
    d.label(62, 24, 192, 18, 'AF123-6', 12, bold=True)
    d.label(62, 42, 192, 14, 'ON–OFF–ON · 2 kutup', 9, color=GRAY)
    for k, row in enumerate('AB'):
        yc = 94+k*68
        y1, y3 = yc-18, yc+18
        stub(d, 60, yc, f'{row}2', False)
        stub(d, 256, y1, f'{row}1', True)
        stub(d, 256, y3, f'{row}3', True)
        d.label(64, yc-16, 30, 13, f'{row}2', 10, 'left')
        d.label(218, y1-16, 34, 13, f'{row}1', 10, 'right')
        d.label(218, y3-16, 34, 13, f'{row}3', 10, 'right')
        line(d, (60, yc), (118, yc))
        dot(d, 118, yc, 3)
        line(d, (118, yc), (176, yc-4))
        for y in (y1, y3):
            line(d, (184, y), (256, y))
            d.circle(184, y, 7, '#ffffff')
    dline(d, 150, 91, 159)
    d.label(62, 198, 192, 14, 'Orta konum (O): iki kutup da açık', 9, color=GRAY)

# ---------- MEAN WELL LRS-50-24 ----------
def meanwell(d, view):
    if view == 0:   # top, 2.8 px/mm, manufacturer drawing orientation
        s, ox, oy = 2.8, 34, 12
        P = lambda x, y: (ox+x*s, oy+y*s)
        d.path([P(0, 2), P(2, 0), P(88, 0), P(88, 1), P(92.5, 1), P(92.5, 82), P(0, 82)], LIGHT, True)
        d.rect(*P(92.5, 2.5), 6.5*s, 79.5*s, LIGHT)
        line(d, P(90.5, 1), P(90.5, 82))
        d.path([P(23, 82), P(25.5, 78.5), P(33.5, 78.5), P(36, 82)])
        d.circle(*P(4.5, 3.5), 3.5*s)
        for x in (20.5, 75.5):
            d.circle(*P(x, 41.5), 3*s)
        d.rect(*P(0, 9.25), 9.5*s, 47.5*s, '#ffffff')
        for i, pin in enumerate(POWER):
            yc = 14+i*9.5
            d.rect(*P(0.6, yc-4.2), 8.3*s, 8.4*s, LIGHT)
            screw(d, *P(4.75, yc), 6*s)
            x, y = P(10.5, yc)
            d.label(x, y-7, 40, 14, f'{i+1}  {pin}', 9, 'left')
            lead(d, pin, P(0, yc), (ox-21, P(0, yc)[1]), 'west')
        x, y = P(4.75, 62)
        d.circle(x, y, 4*s, '#ffffff'); line(d, (x-3, y+3), (x+3, y-3))
        d.label(x+9, y-7, 44, 14, 'V.ADJ', 8, 'left', color=GRAY)
        x, y = P(4.75, 69)
        d.circle(x, y, 2.4*s, '#ffffff')
        d.label(x+9, y-7, 44, 14, 'LED', 8, 'left', color=GRAY)
        d.label(*P(30, 9), 160, 20, 'MEAN WELL', 15, 'left', True)
        d.label(*P(30, 17), 160, 18, 'LRS-50-24', 13, 'left')
        d.label(*P(30, 24.5), 160, 16, '24 V ⎓ 2,2 A', 10, 'left', color=GRAY)
    elif view == 1:  # terminal end, 3.3 px/mm; terminal 1 on the left
        s, ox, oy = 3.3, 23, 26
        P = lambda u, z: (ox+u*s, oy+(30-z)*s)
        d.rect(*P(0, 30), 82*s, 30*s, '#ffffff')
        d.rect(*P(0, 30), 82*s, 1.2*s, LIGHT)
        d.rect(*P(0, 1.2), 82*s, 1.2*s, LIGHT)
        for u in (0, 80.8):
            d.rect(*P(u, 28.8), 1.2*s, 27.6*s, LIGHT)
        d.rect(*P(9.25, 14), 47.5*s, 12.8*s, LIGHT)
        for i, pin in enumerate(POWER):
            u = 14+i*9.5
            d.rect(*P(u-3, 10.5), 6*s, 6*s, '#ffffff')
            d.rect(*P(u-2.2, 7.4), 4.4*s, 2.2*s, METAL)
            x, y = P(u, 7.5)
            lead(d, pin, (x, y), (x, oy+30*s+16), 'south')
            d.label(x-10, oy+2.4*s+4, 20, 14, str(i+1), 10, bold=True)
            d.label(x-16, oy+30*s+24, 32, 14, pin, 9)
        d.label(*P(60, 22), 72, 14, 'kablo girişi', 9, 'left', color=GRAY)
    elif view == 2:  # long side, terminal end on the left
        s, ox, oy = 2.8, 18, 22
        P = lambda x, z: (ox+x*s, oy+(30-z)*s)
        d.path([P(0, 27), P(2, 30), P(97, 30), P(99, 28), P(99, 0), P(0, 0)], LIGHT, True)
        line(d, P(0, 3.5), P(99, 3.5))
        d.circle(*P(6.5, 25), 3.5*s)
        d.rect(*P(9, 26.5), 2*s, 2*s, '#ffffff')
        for x in (10, 84):
            d.circle(*P(x, 15), 3*s)
            for z in (9, 8):
                line(d, P(x-2.5, z), P(x+2.5, z))
        d.rect(*P(21, 26), 12*s, 18*s, '#ffffff')
        d.rect(*P(23.5, 24), 7*s, 11*s, LIGHT)
        for x in (37, 41.5, 46):
            d.rect(*P(x-1.7, 25), 3.4*s, 16*s, '#ffffff', extra='rounded=1;arcSize=50;')
        d.label(*P(0, -2.5), 90, 14, '◂ terminal ucu', 9, 'left', color=GRAY)
        pinrow(d, [(78+i*40, pin) for i, pin in enumerate(POWER)], 154)
    else:
        d.rect(60, 18, 196, 158, LIGHT)
        d.label(62, 24, 192, 18, 'LRS-50-24', 12, bold=True)
        d.label(62, 42, 192, 14, '85–264 V AC  →  24 V DC · 2,2 A', 9, color=GRAY)
        d.rect(134, 84, 48, 48, '#ffffff')
        line(d, (134, 132), (182, 84))
        d.label(136, 87, 22, 16, '~', 15)
        d.label(158, 111, 22, 16, '⎓', 14)
        for i, (pin, y) in enumerate(zip(POWER[:3], (84, 108, 132))):
            stub(d, 60, y, pin, False)
            d.label(64, y-7, 64, 14, f'{i+1}  {pin}' + (' ⏚' if pin == 'FG' else ''), 10, 'left')
        for n, pin, y in ((5, '+V', 96), (4, '−V', 120)):
            stub(d, 256, y, pin, True)
            d.label(188, y-7, 64, 14, f'{pin}  {n}', 10, 'right')
        d.label(62, 152, 192, 14, 'Üretici terminal numaraları', 9, color=GRAY)

# ---------- Motorobit fused IEC C14 inlet (4.2 px/mm) ----------
s = 4.2
def Q(x, y, cx=158, cy=112):
    return (cx+x*s, cy+y*s)
FLANGE = [(-15, -17.5), (15, -17.5), (22.5, -6.5), (24.5, 0), (22.5, 6.5), (15, 17.5),
          (-15, 17.5), (-22.5, 6.5), (-24.5, 0), (-22.5, -6.5)]

def inlet(d, view):
    if view == 1:   # mating face; earth up, fuse drawer down
        d.path([Q(*p) for p in FLANGE], LIGHT, True)
        for x in (-18, 18):
            d.circle(*Q(x, 0), 3.6*s, '#ffffff')
        d.rect(*Q(-13.5, -16), 27*s, 32*s, LIGHT, extra='rounded=1;arcSize=6;')
        d.path([Q(-12, -14.5), Q(12, -14.5), Q(12, -1.5), Q(8.5, 2), Q(-8.5, 2), Q(-12, -1.5)], '#ffffff', True)
        for key, x, y in (('L', -7, -5), ('PE', 0, -9.5), ('N', 7, -5)):
            d.rect(*Q(x-1.1, y-2.2), 2.2*s, 4.4*s, METAL)
            lx, ly = Q(x, y)
            d.label(lx-14, ly+10, 28, 13, key, 10, bold=True)
            lead(d, key, Q(x, y-2.2), Q(x, -21.5), 'north')
        d.rect(*Q(-12, 3.8), 24*s, 11*s, '#ffffff', extra='rounded=1;arcSize=8;')
        d.rect(*Q(-3, 3.8), 6*s, 1.6*s, LIGHT)
        fuse(d, Q(-9, 10)[0], Q(0, 10)[1], 30, 11)
        d.label(*Q(0.5, 8.4), 44, 14, 'SİGORTA', 8, 'left', color=GRAY)
        d.label(40, 192, 236, 14, 'Önden bakış · kordon tarafı', 9, color=GRAY)
    elif view == 3:  # rear, from the terminal side (mirrored)
        d.path([Q(*p) for p in FLANGE], LIGHT, True)
        for x in (-18, 18):
            d.circle(*Q(x, 0), 3.6*s, '#ffffff')
        d.rect(*Q(-13, -15.5), 26*s, 31*s, '#ffffff', extra='rounded=1;arcSize=5;')
        d.rect(*Q(5, -6.5), 4.6*s, 18*s, METAL, extra='rounded=1;arcSize=10;')
        for y in (-3.5, 7.5):
            screw(d, *Q(7.3, y), 3.4*s)
        for key, x, y, txt in (('PE', 0, -10.5, 'PE ⏚'), ('N', -7.5, -2, 'N'), ('F', -7.5, 8.5, 'F')):
            left = key == 'PE'
            d.rect(*Q(x-3.5, y-3.5), 7*s, 7*s, LIGHT)
            d.rect(*Q(x-0.7, y-3.1), 1.4*s, 6.2*s, METAL)
            lx, ly = Q(x, y)
            d.label(lx+17, ly-8, 40, 16, txt, 10, 'left', True)
            if key == 'PE':
                lead(d, key, Q(x, y-3.1), Q(x, -21.5), 'north')
            else:
                ly2 = y-2 if key == 'N' else y
                lead(d, key, Q(x-3.5, ly2), Q(-28.5, ly2), 'west')
        d.label(8, 210, 300, 12, 'Arkadan bakış · F: sigortalı L çıkışı', 9, color=GRAY)
        d.label(8, 223, 300, 12, 'Metal köprü L pimini sigortaya bağlar (kablo ucu değil)', 9, color=GRAY)
    elif view == 2:  # profile; mating face up, earth side on the right
        X = lambda u: 158+u*s
        Z = lambda z: 18+z*s
        d.rect(X(-16), Z(0), 32*s, 3*s, LIGHT, extra='rounded=1;arcSize=20;')
        d.rect(X(-17.5), Z(3), 35*s, 2*s, LIGHT)
        d.rect(X(-15.5), Z(5), 31*s, 22*s, LIGHT)
        for u in (-15.5, 15.5):
            k = 1 if u < 0 else -1
            d.path([(X(u), Z(7)), (X(u-1.4*k), Z(9.5)), (X(u-1.4*k), Z(15)), (X(u), Z(17))], LIGHT, True)
        d.rect(X(-10.5), Z(27), 15*s, 1.4*s, METAL)
        d.label(X(-17.5)-58, Z(4)-7, 44, 14, 'panel', 9, 'right', color=GRAY)
        line(d, (X(-17.5)-12, Z(4)), (X(-17.5)-2, Z(4)))
        for key, u in (('F', -8.5), ('N', 2), ('PE', 9)):
            tab(d, X(u), Z(27), 13, 34)
            lead(d, key, (X(u), Z(27)+34), (X(u), Z(27)+44), 'south')
            d.label(X(u)-16, Z(27)+51, 32, 14, key, 10, bold=True)
        d.label(X(-16), 3, 90, 12, '◂ sigorta tarafı', 9, 'left', color=GRAY)
        d.label(X(16)-90, 3, 90, 12, 'PE tarafı ▸', 9, 'right', color=GRAY)
    else:
        d.rect(60, 18, 196, 168, LIGHT)
        d.label(62, 24, 192, 18, 'AC GİRİŞİ', 12, bold=True)
        d.label(62, 42, 192, 14, 'IEC C14 · sigortalı', 9, color=GRAY)
        rows = (('L', 'F', 'F (L)', 84), ('N', 'N', 'N', 118), ('PE', 'PE', 'PE ⏚', 152))
        for pin, port, txt, y in rows:
            d.rect(72, y-3, 12, 6, METAL)
            d.label(68, y-18, 24, 13, pin, 9, color=GRAY)
            line(d, (84, y), (256, y) if pin != 'L' else (138, y))
            stub(d, 256, y, port, True)
            d.label(196, y-17, 56, 14, txt, 10, 'right')
        fuse(d, 138, 84, 40, 12)
        line(d, (178, 84), (256, 84))
        d.label(132, 92, 52, 12, 'sigorta', 8, color=GRAY)
        earth(d, 120, 152)

parts = [
    ('Jinghan', 'AF123-6', 'ON–OFF–ON mini rocker anahtar · 2 kutup (DPDT) · 6 terminal', SW,
     'A1–A3 ve B1–B3 arka görünüşteki konum kodlarıdır. Ortak uçlar (A2, B2) ve I/II konumlarının hangi uca bağladığı tipik DPDT yapısına göre çizildi; süreklilik ölçümüyle doğrula.',
     rocker, rocker_symbol, ROCKER, {0: 166, 1: 224, 2: 222, 3: 166, 4: 226}),
    ('MEAN WELL', 'LRS-50-24', 'AC/DC güç kaynağı · 85–264 V AC giriş · 24 V DC 2,2 A çıkış · 99 × 82 × 30 mm', PS,
     'Terminal sırası üretici çiziminden: 1 AC/L, 2 AC/N, 3 FG ⏚, 4 −V, 5 +V. Ön görünüş terminal (kablo girişi) ucundan bakıştır. V.ADJ ve LED konumu temsilidir.',
     meanwell, None, POWER, {0: 254, 1: 184, 2: 166, 4: 186}),
    ('Motorobit', 'KOM.KNN.03.000046', 'IEC C14 sigortalı erkek güç girişi · flanşlı panel montaj · 36 mm vida aralığı', INLET,
     'Arka görünüş ürün fotoğrafına göre çizildi: üstte PE, solda N, altta sigorta çıkışı F. Sağdaki metal köprü L pimini sigortaya bağlar. F yolunu süreklilik ölçümüyle doğrula.',
     inlet, None, INLET_REAR, {1: 210, 3: 240, 2: 210, 4: 196}),
]
views = {0: 'Üst görünüş', 1: 'Ön görünüş', 2: 'Yan görünüş', 3: 'Arka görünüş', 4: 'Bağlantı sembolü'}
catalog_name = 'ELV1-revision-konnektorler.drawio'
library_name = 'ELV1-revision-konnektor-kutuphanesi.xml'
catalog = E.parse(current/catalog_name).getroot()
for page in list(catalog)[5:]:
    catalog.remove(page)
lib = E.parse(current/library_name).getroot()
entries = json.loads(lib.text)[:32]
existing = {item['title'] for item in entries}
for index, (brand, part, desc, source, note, illustrate, symbol, pins, heights) in enumerate(parts):
    model, root = graph()
    model.set('pageHeight', '1020'); model.set('pageWidth', '1120')
    diagram = E.SubElement(catalog, 'diagram', id=f'power{index}', name=part)
    diagram.append(model)
    d = Drawing(root, '1', 'heading')
    d.label(56, 31, 1008, 42, f'{brand} {part}', 29, 'left', True)
    d.label(56, 76, 1008, 24, desc, 14, 'left')
    d.rect(56, 110, 1008, 1, INK)
    row_h = 266 if len(heights) > 4 else 340
    for slot, (view, h) in enumerate(heights.items()):
        item, ir = graph()
        title = f'{brand} {part} | {views[view]}'
        assert title not in existing
        obj = E.SubElement(ir, 'object', id='part', label='', manufacturer=brand, partNumber=part,
                           view=views[view], description=desc, source=source, note=note, tooltip=title)
        group = E.SubElement(obj, 'mxCell', parent='1', vertex='1', connectable='0',
                             style='group;html=1;recursiveResize=0;')
        E.SubElement(group, 'mxGeometry', x='0', y='0', width='316', height=str(h), **{'as': 'geometry'})
        drawer = Drawing(ir, 'part', 'detail')
        if view == 4:
            (symbol or illustrate)(drawer) if symbol else illustrate(drawer, 4)
        else:
            illustrate(drawer, view)
        expected = set(INLET_FRONT if index == 2 and view == 1 else pins)
        terminals = [n.get('terminal') for n in ir.findall('./object[@terminal]')]
        assert len(terminals) == len(expected) and set(terminals) == expected, (part, view, terminals)
        entries.append(dict(title=title, w=316, h=h, aspect='fixed', xml=E.tostring(item, encoding='unicode')))
        col, row = slot % 2, slot//2
        x = 64+col*514
        y = 128+row*row_h
        d.label(x, y, 480, 24, views[view], 15, 'left', True)
        for node in list(ir)[2:]:
            node = copy.deepcopy(node)
            node.set('id', f'view{view}-'+node.get('id'))
            cell = node if node.tag == 'mxCell' else node.find('mxCell')
            if cell.get('parent') == '1':
                geo = cell.find('mxGeometry')
                geo.set('x', str(x+82)); geo.set('y', str(y+26))
            else:
                cell.set('parent', f'view{view}-'+cell.get('parent'))
            root.append(node)
    d.rect(56, 927, 1008, 1, INK)
    d.label(56, 939, 1008, 35, note, 12, 'left')
    d.label(56, 980, 1008, 22, 'Üretici teknik çizimi' if index == 1 else 'Ürün sayfası ve fotoğraflar',
            12, 'left', True, '#235691', source)
lib.text = json.dumps(entries, ensure_ascii=False, indent=2)
print('entries', len(entries))
E.indent(catalog, space='  ')
E.ElementTree(catalog).write(out/catalog_name, encoding='utf-8', xml_declaration=True)
E.ElementTree(lib).write(out/library_name, encoding='utf-8')
