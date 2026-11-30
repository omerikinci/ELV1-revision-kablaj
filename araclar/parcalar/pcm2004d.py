"""Xiamen Precise PCM2004D-FL-YBW-01 — 20x4 karakter LCD modül (LED arka ışık)."""
from ortak import INK, LIGHT, METAL, GRAY, port, stub, line, drect

PX = 2.8  # px/mm — tüm fiziksel görünüşlerde aynı ölçek
W = 460

# Üretici çiziminden (PCM2004D): 16 pinli arayüz (1..14 lojik/veri, 15..16 LED arka ışık)
PIN_DEFS = (
    ('1', 'VSS'), ('2', 'VDD'), ('3', 'V0'), ('4', 'RS'),
    ('5', 'R/W'), ('6', 'E'), ('7', 'DB0'), ('8', 'DB1'),
    ('9', 'DB2'), ('10', 'DB3'), ('11', 'DB4'), ('12', 'DB5'),
    ('13', 'DB6'), ('14', 'DB7'), ('15', 'A'), ('16', 'K'),
)
PINS = tuple(f'{n} {s}' for n, s in PIN_DEFS)

# PCB 98,0 x 60,0 mm — W=460 içinde yatay ortalı
PCB_W, PCB_H = 98.0, 60.0
BX = (W - PCB_W * PX) / 2  # 92.8 px
PORT_XS = tuple(27.5 + i * 27.0 for i in range(16))  # 27 px aralık (>= 20 px)
HOLES = ((2.5, 2.5), (95.5, 2.5), (2.5, 57.5), (95.5, 57.5))  # 4-Ø2,5, 93x55 mm


def _fanout(d, pin_xs, pad_y, exit_y, port_y, order):
    """16 pini üstteki eşit aralıklı port sırasına kesişmeden dağıtır."""
    for slot, idx in enumerate(order):
        num, sym = PIN_DEFS[idx]
        key = PINS[idx]
        px = PORT_XS[slot]
        ax = pin_xs[idx]
        d.label(px - 13, 2, 26, 12, sym, 8, bold=(idx == 0))
        d.label(px - 11, 14, 22, 11, num, 8, bold=(idx == 0), color=INK if idx == 0 else GRAY)
        d.path([(ax, pad_y), (ax, exit_y), (px, port_y + 13), (px, port_y + 5)])
        port(d, key, px, port_y, 'north')


def _holes(d, by):
    for hx, hy in HOLES:
        cx, cy = BX + hx * PX, by + hy * PX
        d.circle(cx, cy, 4.4 * PX, METAL)
        d.circle(cx, cy, 2.5 * PX, '#ffffff')


def _pads(d, pin_xs, cy):
    for i, x in enumerate(pin_xs):
        if i == 0:
            d.rect(x - 1.0 * PX, cy - 1.0 * PX, 2.0 * PX, 2.0 * PX, METAL)
        else:
            d.circle(x, cy, 2.0 * PX, METAL)
        d.circle(x, cy, 1.0 * PX, '#ffffff')


def on_gorunus(d):
    by = 98.0
    P = lambda x, y: (BX + x * PX, by + y * PX)

    # PCB gövdesi (98,0 x 60,0 mm) ve 4 montaj deliği (93,0 x 55,0 mm)
    d.rect(*P(0, 0), PCB_W * PX, PCB_H * PX, LIGHT)
    _holes(d, by)

    # Metal çerçeve (87,3 x 41,7 mm) ve görünür alan V.A. (76,0 x 25,2 mm)
    bz_x, bz_y = 5.35, 9.15
    d.rect(*P(bz_x, bz_y), 87.3 * PX, 41.7 * PX, '#ffffff', extra='rounded=1;arcSize=3;')
    # Çerçeve üst/alt büküm kabartma çizgileri (çizimdeki gibi)
    line(d, P(bz_x + 3.0, bz_y + 2.6), P(bz_x + 84.3, bz_y + 2.6))
    line(d, P(bz_x + 3.0, bz_y + 39.1), P(bz_x + 84.3, bz_y + 39.1))

    # Görünür ekran alanı (V.A. 76,0 x 25,2 mm)
    va_x, va_y = 9.8, 17.4
    d.rect(*P(va_x, va_y), 76.0 * PX, 25.2 * PX, LIGHT, extra='rounded=1;arcSize=4;')

    # 20x4 karakter aktif alanı (66,6 x 20,8 mm, V.A. içinde ortalı)
    aa_x, aa_y = va_x + (76.0 - 66.6) / 2, va_y + (25.2 - 20.8) / 2
    d.rect(*P(aa_x, aa_y), 66.6 * PX, 20.8 * PX, '#ffffff', stroke=GRAY)
    for r in range(1, 4):
        y = aa_y + r * 5.35 - 0.3
        d.path([P(aa_x, y), P(aa_x + 66.6, y)])
        d.root[-1].set('style', d.root[-1].get('style').replace(INK, '#cccccc'))
    for c in range(1, 20):
        x = aa_x + c * 3.35 - 0.2
        d.path([P(x, aa_y), P(x, aa_y + 20.8)])
        d.root[-1].set('style', d.root[-1].get('style').replace(INK, '#dddddd'))
    d.label(BX + va_x * PX, by + va_y * PX, 76.0 * PX, 25.2 * PX, '20×4 KARAKTER LCD', 10, bold=True, color=GRAY)

    # Sağ kenardaki dahili LED arka ışık lehim pedleri (A/K — 15/16 ile paralel, port değil)
    ak_x = 89.2
    for yy, txt in ((23.0, 'A'), (37.0, 'K')):
        d.circle(*P(ak_x, yy), 1.4 * PX, METAL)
        d.label(BX + ak_x * PX - 8, by + (yy + (-4.2 if txt == 'A' else 1.5)) * PX, 16, 11, txt, 8, color=GRAY)
    for yy in (27.5, 32.5):
        d.circle(*P(ak_x, yy), 1.0 * PX, '#ffffff')

    # 16 pinli başlık (üst-sol: Pin 1 x=10,0 mm, y=2,5 mm, P=2,54 mm)
    pin_xs = [BX + (10.0 + i * 2.54) * PX for i in range(16)]
    pad_cy = by + 2.5 * PX
    _pads(d, pin_xs, pad_cy)
    d.marker(pin_xs[0], by + 7.6 * PX, down=False)
    d.label(pin_xs[0] - 18, pad_cy - 6, 13, 12, '1', 8, 'right', bold=True)
    d.label(pin_xs[15] + 5, pad_cy - 6, 18, 12, '16', 8, 'left', color=GRAY)

    _fanout(d, pin_xs, pad_cy - 1.0 * PX, by - 9, 32, range(16))
    d.label(16, 274, W - 32, 15, 'Önden bakış (ekran yüzü) · Pin 1 solda (kare ped) · 98,0 × 60,0 mm', 9, color=GRAY)


def arka_gorunus(d):
    by = 98.0
    P = lambda x, y: (BX + x * PX, by + y * PX)

    # PCB gövdesi (arkadan bakış — yatay aynalı)
    d.rect(*P(0, 0), PCB_W * PX, PCB_H * PX, LIGHT)
    _holes(d, by)

    # Çerçeve arka izdüşümü (kesikli) ve büküm tırnakları
    bz_x, bz_y = 98.0 - 5.35 - 87.3, 9.15
    drect(d, *P(bz_x, bz_y), 87.3 * PX, 41.7 * PX)
    for tx in (18.0, 49.0, 80.0):
        for ty in (bz_y - 1.2, bz_y + 41.7 - 0.6):
            d.rect(*P(tx - 2.5, ty), 5.0 * PX, 1.8 * PX, METAL)

    # Temsili COB denetleyici (U1) ve sürücü alanları (U2, U3)
    for cx, cy, lbl in ((28.0, 31.0, 'U1'), (52.0, 31.0, 'U2'), (74.0, 31.0, 'U3')):
        d.circle(*P(cx, cy), 14.0 * PX, '#ffffff')
        d.label(BX + cx * PX - 14, by + cy * PX - 7, 28, 14, lbl, 9, color=GRAY)

    # Sol kenarda arka ışık A/K lehim pedleri (aynalı)
    ak_x = 98.0 - 89.2
    for yy, txt in ((23.0, 'A'), (37.0, 'K')):
        d.circle(*P(ak_x, yy), 1.4 * PX, METAL)
        d.label(BX + ak_x * PX - 8, by + (yy + (-4.2 if txt == 'A' else 1.5)) * PX, 16, 11, txt, 8, color=GRAY)

    # 16 pinli başlık (üst-sağda, aynalı: Pin 16 solda x=49,9 mm, Pin 1 sağda x=88,0 mm)
    pin_xs = [BX + (98.0 - (10.0 + i * 2.54)) * PX for i in range(16)]
    pad_cy = by + 2.5 * PX
    _pads(d, pin_xs, pad_cy)
    d.marker(pin_xs[0], by + 7.6 * PX, down=False)
    d.label(pin_xs[0] + 5, pad_cy - 6, 13, 12, '1', 8, 'left', bold=True)
    d.label(pin_xs[15] - 23, pad_cy - 6, 18, 12, '16', 8, 'right', color=GRAY)

    # Soldan sağa 16..1 sırası — çizgiler kesişmez
    _fanout(d, pin_xs, pad_cy - 1.0 * PX, by - 9, 32, range(15, -1, -1))
    d.label(16, 274, W - 32, 15, 'Arkadan bakış (lehim yüzü) · Pin 1 sağda (kare ped) · COB konumu temsilidir', 9, color=GRAY)


def ust_gorunus(d):
    # Üst kenardan bakış: ekran aşağı (ön yüz), PCB/COB yukarı (arka yüz); sol=sol (Pin 1 solda)
    y_cob = 96.0
    y_pcb = y_cob + 3.1 * PX     # 104.68 (COB maks. 3,1 mm)
    y_bz = y_pcb + 1.6 * PX      # 109.16 (PCB 1,6 mm)
    bz_h = 9.3 * PX              # 26.04 (LED BKL çerçeve yüksekliği 9,3 mm)
    # Toplam kalınlık: 3,1 + 1,6 + 9,3 = 14,0 mm maks.

    # Arka COB çıkıntısı (arka planda kesikli) ve çerçeve tırnakları
    d.rect(BX + 18.0 * PX, y_cob + 1.5, 62.0 * PX, 3.1 * PX - 1.5, '#ffffff', stroke='#999999',
           extra='rounded=1;arcSize=25;dashed=1;dashPattern=3 2;')
    for tx in (18.0, 49.0, 80.0):
        d.rect(BX + (tx - 2.5) * PX, y_pcb - 1.6 * PX, 5.0 * PX, 1.6 * PX, METAL)

    # PCB kesiti (98,0 x 1,6 mm)
    d.rect(BX, y_pcb, PCB_W * PX, 1.6 * PX, LIGHT)

    # Metal çerçeve (87,3 x 9,3 mm) ve cam/polarizör ön yüzeyi
    d.rect(BX + 5.35 * PX, y_bz, 87.3 * PX, bz_h, LIGHT)
    d.rect(BX + 9.8 * PX, y_bz + bz_h - 2.2 * PX, 76.0 * PX, 2.2 * PX, '#ffffff')

    # 16 pin lehim delikleri / üst kenar temas noktaları
    pin_xs = [BX + (10.0 + i * 2.54) * PX for i in range(16)]
    for x in pin_xs:
        d.rect(x - 1.8, y_pcb - 1.5, 3.6, 1.6 * PX + 3.0, METAL)
    d.marker(pin_xs[0], y_bz + bz_h + 7, down=False)
    d.label(pin_xs[0] - 18, y_bz + bz_h + 1, 13, 12, '1', 8, 'right', bold=True)

    _fanout(d, pin_xs, y_pcb - 1.5, y_cob - 8, 32, range(16))

    # Açıklayıcı yön ve kalınlık etiketleri
    rx = BX + PCB_W * PX
    line(d, (rx + 2, y_pcb + 0.8 * PX), (rx + 8, y_pcb + 0.8 * PX))
    d.label(rx + 10, y_pcb - 5, 76, 14, 'PCB (1,6 mm)', 8, 'left', color=GRAY)
    d.label(rx + 10, y_bz + 6, 76, 14, 'Çerçeve (9,3)', 8, 'left', color=GRAY)
    d.label(BX + 5.35 * PX, y_bz + bz_h + 14, 87.3 * PX, 14, '▾ ön yüz (ekran) · toplam kalınlık 14,0 mm maks.', 9, color=GRAY)
    d.label(16, 174, W - 32, 15, 'Üstten bakış (16 pin kenarı) · Pin 1 solda · LED arka ışık profili', 9, color=GRAY)


def sembol(d):
    bx, by, bw, bh = 110, 14, 240, 274
    d.rect(bx, by, bw, bh, LIGHT)
    d.label(bx + 4, by + 6, bw - 8, 18, 'PCM2004D-FL-YBW-01', 12, bold=True)
    d.label(bx + 4, by + 24, bw - 8, 14, '20×4 karakter LCD · 5 V · LED arka ışık', 9, color=GRAY)

    # Sol: besleme, kontrast, kontrol ve arka ışık (8 pin)
    left_pins = (
        ('1 VSS', '1 VSS (GND)'),
        ('2 VDD', '2 VDD (+5V)'),
        ('3 V0', '3 V0 (Kontrast)'),
        ('4 RS', '4 RS'),
        ('5 R/W', '5 R/W'),
        ('6 E', '6 E'),
        ('15 A', '15 A (LED+)'),
        ('16 K', '16 K (LED−)'),
    )
    # Sağ: 8 bit veri yolu DB0..DB7 (8 pin)
    right_pins = tuple((f'{7 + i} DB{i}', f'DB{i} {7 + i}') for i in range(8))

    for k, (key, txt) in enumerate(left_pins):
        y = 70 + k * 26
        stub(d, bx, y, key, False)
        d.label(bx + 6, y - 7, 118, 14, txt, 9, 'left', bold=(k in (0, 1)))
    # Kontrol / arka ışık arası ayırıcı
    d.path([(bx + 6, 213), (bx + 114, 213)])
    d.root[-1].set('style', d.root[-1].get('style').replace(INK, '#888888') + 'dashed=1;dashPattern=3 2;')

    for k, (key, txt) in enumerate(right_pins):
        y = 70 + k * 26
        stub(d, bx + bw, y, key, True)
        d.label(bx + bw - 106, y - 7, 100, 14, txt, 9, 'right')

    d.label(bx + 4, by + bh - 18, bw - 8, 14, 'STN sarı-yeşil · S6A0069 / HD44780 uyumlu', 9, color=GRAY)


PARCA = dict(
    brand='Xiamen Precise',
    part='PCM2004D-FL-YBW-01',
    desc='20×4 karakter LCD modül · STN sarı-yeşil LED arka ışık · 5 V · 98 × 60 × 14 mm · 16 pin (2,54 mm)',
    source='https://www.limpulsion.fr/upload/docs/PCM2004DFLYBS.PDF',
    source_label='Üretici teknik çizimi (Xiamen Precise PCM2004D)',
    note=(
        'Pin sırası ve ölçüler Xiamen Precise PCM2004D veri sayfasından: 1 VSS–14 DB7, 15 A (LED+), 16 K (LED−). '
        'Sağdaki A/K pedleri dahili arka ışık lehim uçlarıdır (15/16 ile paralel). Görünür alan çizimde 76,0×25,2 mm (tabloda 78,0×25,2 mm); '
        'LED arka ışık toplam kalınlığı 14,0 mm maks.'
    ),
    pins=PINS,
    w=W,
    views=[
        ('Ön görünüş', 298, on_gorunus),
        ('Arka görünüş', 298, arka_gorunus),
        ('Üst görünüş', 198, ust_gorunus),
        ('Bağlantı sembolü', 300, sembol),
    ],
)
