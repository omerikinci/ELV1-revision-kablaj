"""KLS Electronic L-KLS1-151-W — USB 2.0 Tip-B dişi, 90° yatay THT konnektör.

Ölçüler ve pin düzeni kaynakları:
- Üretici teknik çizimi (KLS, Rev V1 2026-09-24):
  https://img.klsele.com/admin/product_upload/20261106104132L-KLS1-151-x.pdf
- Eski KLS revizyonu (2018-03-01, çapraz kontrol):
  https://cdn.promelec.ru/upload/items/2025/12/23/kls~l-kls1-151-X_.pdf
- KLS katalog sayfası (eşleşme yüzünde 1–4 pin numaraları):
  https://www.piekarz.pl/pdf/17803/
- USB 2.0 Tip-B yatay dişi pin + PCB düzeni doğrulaması (Same Sky UJ2-BH-TH):
  https://www.sameskydevices.com/product/resource/uj2-bh-th.pdf
"""
from ortak import INK, LIGHT, METAL, GRAY, port, lead, stub, line, dline, earth

PX = 8.0    # px/mm — tüm fiziksel görünüşlerde aynı ölçek
W = 336
CX = W / 2  # 168.0

PINS = ('1 VBUS', '2 D−', '3 D+', '4 GND', 'SH1', 'SH2')

# KLS 2026 (Rev V1) temel ölçüler (mm)
BODY_W = 12.20        # gövde genişliği (2018: 12,15)
BODY_H = 10.85        # gövde yüksekliği (dış dudakla 11,10; 2018: 10,60 / 11,00)
BODY_L = 16.60        # gövde uzunluğu ön–arka (2018: 16,30)
SHIELD_OUT_W = 14.00  # kıvrık şasi bacakları dış genişliği (2018: 14,05)
SH_SPAN = 12.04       # şasi deliği aralığı (±6,02 mm)
SH_X = SH_SPAN / 2
PIN_DX = 2.50         # yatay sinyal pin aralığı (±1,25 mm)
PIN_DY = 2.00         # ön–arka sinyal pin sırası aralığı
FRONT_TO_SH = 10.45   # eşleşme yüzünden şasi bacağına mesafe
SH_TO_PFRONT = 2.50   # şasi bacağından ön pin sırasına (3,4) mesafe (Rev V1; 2018: 2,71)
SH_TO_PREAR = 4.50    # şasi bacağından arka pin sırasına (1,2) mesafe (Rev V1; 2018: 4,71)
PIN_L = 3.00          # sinyal pin uzunluğu (2018: 2,80)
SH_L = 3.41           # şasi bacağı uzunluğu (Rev V1; 2018: 3,20)
OPEN_W = 8.50         # iç ağız genişliği
OPEN_H = 7.78         # iç ağız yüksekliği (2018: 8,05)
CORE_W = 5.50         # beyaz plastik çekirdek genişliği (2018: 5,50)
CORE_H = 3.18         # beyaz plastik çekirdek yüksekliği (2018: 3,18)

SRC = 'https://img.klsele.com/admin/product_upload/20261106104132L-KLS1-151-x.pdf'


def _fan_lead(d, key, ax, ay, bx, by, y_bend, axis, dashed=False):
    """Pin ucundan gövde dışına çakışmasız dik kırımlı bağlantı hattı + port."""
    d.path([(ax, ay), (ax, y_bend), (bx, y_bend)])
    if dashed:
        cell = d.root[-1]
        cell.set('style', cell.get('style') + 'dashed=1;dashPattern=3 2;')
    lead(d, key, (bx, y_bend), (bx, by), axis, dashed=dashed)


def _side_lead(d, key, ax, ay, bx, by, x_bend, axis, dashed=False):
    """Yatay çıkış için kademeli bağlantı hattı + port."""
    d.path([(ax, ay), (x_bend, ay), (x_bend, by)])
    if dashed:
        cell = d.root[-1]
        cell.set('style', cell.get('style') + 'dashed=1;dashPattern=3 2;')
    lead(d, key, (x_bend, by), (bx, by), axis, dashed=dashed)


def on(d):
    """Ön görünüş: eşleşme yüzü (önden bakış), pahlı köşeler üstte, PCB altta."""
    y_top = 60.0
    bw, bh = BODY_W * PX, BODY_H * PX
    y_pcb = y_top + bh

    # Dış metal kılıf
    d.rect(CX - bw / 2, y_top, bw, bh, LIGHT, extra='rounded=1;arcSize=4;')

    # USB-B iç boşluğu (üst iki köşesi 45° pahlı)
    ow, oh = OPEN_W * PX, OPEN_H * PX
    ox1, ox2 = CX - ow / 2, CX + ow / 2
    oy1 = y_top + (bh - oh) / 2
    oy2 = oy1 + oh
    ch = 11.5  # ~1,45 mm köşe pahı
    d.path([
        (ox1 + ch, oy1), (ox2 - ch, oy1),
        (ox2, oy1 + ch), (ox2, oy2),
        (ox1, oy2), (ox1, oy1 + ch),
    ], '#ffffff', True)

    # İki yan yay girintisi
    for sgn in (-1, 1):
        wx = ox2 if sgn > 0 else ox1
        d.path([(wx, oy1 + 20), (wx - sgn * 5, oy1 + 24),
                (wx - sgn * 5, oy1 + 38), (wx, oy1 + 42)], LIGHT, True)

    # Merkezdeki beyaz plastik dil / çekirdek (5,50 × 3,18 mm)
    cw, ch_c = CORE_W * PX, CORE_H * PX
    cy_c = (oy1 + oy2) / 2 + 2
    d.rect(CX - cw / 2, cy_c - ch_c / 2, cw, ch_c, LIGHT)

    # 4 kontak: üst sıra 2 D− (sol) ve 1 VBUS (sağ); alt sıra 3 D+ (sol) ve 4 GND (sağ)
    dx_c = (PIN_DX / 2) * PX  # 10 px
    for sgn in (-1, 1):
        d.rect(CX + sgn * dx_c - 4, cy_c - ch_c / 2 - 5, 8, 5, METAL)
        d.rect(CX + sgn * dx_c - 4, cy_c + ch_c / 2, 8, 5, METAL)

    # Pin 1 üçgen işareti (sağ-üst kontak yanında)
    d.marker(CX + dx_c + 14, cy_c - ch_c / 2 - 9, down=True)

    # Kıvrımlı şasi bacakları (SH1 sol, SH2 sağ)
    sh_tip_y = y_pcb + SH_L * PX
    for sgn in (-1, 1):
        x0 = CX + sgn * (BODY_W / 2) * PX
        x_out = CX + sgn * (SHIELD_OUT_W / 2) * PX
        x_hole = CX + sgn * SH_X * PX
        d.path([
            (x0, y_pcb - 4),
            (x_out, y_pcb + 13),
            (x_hole + sgn * 3, sh_tip_y),
            (x_hole - sgn * 3, sh_tip_y),
            (x_out - sgn * 6, y_pcb + 13),
            (x0 - sgn * 5, y_pcb),
        ], METAL, True)

    # Aşağı inen sinyal pinleri (önde 3/4, arkada 2/1 aynı hizada)
    pin_tip_y = y_pcb + PIN_L * PX
    for sgn in (-1, 1):
        d.rect(CX + sgn * dx_c - 2.5, y_pcb, 5, PIN_L * PX, METAL)

    # Üst kontaklar (2 D−, 1 VBUS) yukarıya (north)
    _fan_lead(d, '2 D−', CX - dx_c, cy_c - ch_c / 2 - 5, CX - 38, 33, 49, 'north')
    d.label(CX - 38 - 25, 10, 50, 14, '2 D−', 9)
    _fan_lead(d, '1 VBUS', CX + dx_c, cy_c - ch_c / 2 - 5, CX + 38, 33, 49, 'north')
    d.label(CX + 38 - 25, 10, 50, 14, '1 VBUS', 9, bold=True)

    # Alt kontaklar (3 D+, 4 GND) ve şasi bacakları (SH1, SH2) aşağıya (south)
    y_port = 192
    south_items = [
        ('SH1', CX - SH_X * PX, sh_tip_y, CX - 96, 181),
        ('3 D+', CX - dx_c, pin_tip_y, CX - 32, 177),
        ('4 GND', CX + dx_c, pin_tip_y, CX + 32, 177),
        ('SH2', CX + SH_X * PX, sh_tip_y, CX + 96, 181),
    ]
    for key, ax, ay, bx, yb in south_items:
        _fan_lead(d, key, ax, ay, bx, y_port, yb, 'south')
        d.label(bx - 24, y_port + 8, 48, 13, key, 9)

    d.label(8, 215, W - 16, 14, 'Önden bakış (eşleşme yüzü) · pahlı köşeler üstte · 1 sağ-üst', 9, color=GRAY)


def ust(d):
    """Üst görünüş: bileşen tarafından bakış (ağız altta, arka kapak üstte)."""
    bw, bl = BODY_W * PX, BODY_L * PX
    y_rear = 62.0
    y_front = y_rear + bl
    y_sh = y_front - FRONT_TO_SH * PX
    y_pf = y_sh - SH_TO_PFRONT * PX
    y_pr = y_sh - SH_TO_PREAR * PX
    dx = (PIN_DX / 2) * PX

    # Metal üst gövde ve yan şasi bacakları çıkıntısı
    ear_w = (SHIELD_OUT_W - BODY_W) * PX / 2
    d.rect(CX - SHIELD_OUT_W * PX / 2, y_sh - 7, ear_w + 4, 14, METAL)
    d.rect(CX + BODY_W * PX / 2 - 4, y_sh - 7, ear_w + 4, 14, METAL)
    d.rect(CX - bw / 2, y_rear, bw, bl, LIGHT)

    # Üst metal kapak detayları (arka kapak dikişi ve yan kilit tırnakları)
    line(d, (CX - bw / 2, y_rear + 18), (CX + bw / 2, y_rear + 18))
    for sgn in (-1, 1):
        d.rect(CX + sgn * 24 - 6, y_front - 14, 12, 8, '#ffffff')

    # Alttaki 4 sinyal pini izdüşümü (kesikli daireler — bileşen tarafından bakış)
    # Arka sıra: 2 D− (sol), 1 VBUS (sağ); Ön sıra: 3 D+ (sol), 4 GND (sağ)
    for px, py in ((CX - dx, y_pr), (CX + dx, y_pr), (CX - dx, y_pf), (CX + dx, y_pf)):
        d.cell(px - 4.5, py - 4.5, 9, 9,
               f'ellipse;fillColor=#ffffff;strokeColor={INK};dashed=1;dashPattern=2 2;')

    # Pin 1 üçgen işareti (sağ-arka pin)
    d.marker(CX + dx + 13, y_pr, down=False)

    # Arka sıra (2 D−, 1 VBUS) kuzeye (kesikli)
    _fan_lead(d, '2 D−', CX - dx, y_pr - 4.5, CX - 38, 33, 50, 'north', dashed=True)
    d.label(CX - 38 - 25, 10, 50, 14, '2 D−', 9)
    _fan_lead(d, '1 VBUS', CX + dx, y_pr - 4.5, CX + 38, 33, 50, 'north', dashed=True)
    d.label(CX + 38 - 25, 10, 50, 14, '1 VBUS', 9, bold=True)

    # Ön sıra (3 D+ sola, 4 GND sağa, kesikli) + şasi (SH1 sola, SH2 sağa, düz)
    _side_lead(d, '3 D+', CX - dx - 4.5, y_pf, CX - 92, 84, CX - 68, 'west', dashed=True)
    d.label(CX - 110, 64, 42, 14, '3 D+', 9)
    _side_lead(d, '4 GND', CX + dx + 4.5, y_pf, CX + 92, 84, CX + 68, 'east', dashed=True)
    d.label(CX + 68, 64, 42, 14, '4 GND', 9)

    _side_lead(d, 'SH1', CX - SHIELD_OUT_W * PX / 2, y_sh, CX - 92, 124, CX - 68, 'west')
    d.label(CX - 108, 132, 36, 13, 'SH1', 9)
    _side_lead(d, 'SH2', CX + SHIELD_OUT_W * PX / 2, y_sh, CX + 92, 124, CX + 68, 'east')
    d.label(CX + 72, 132, 36, 13, 'SH2', 9)

    d.label(CX - 48, y_front + 3, 96, 13, '▾ eşleşme yüzü', 8, color=GRAY)
    d.label(8, 215, W - 16, 14, 'Üstten bakış (bileşen tarafı) · kesikli: alttaki pinler', 9, color=GRAY)


def yan(d):
    """Yan görünüş: sağdan bakış (SH2 / Pin 1–4 tarafı), eşleşme yüzü solda, PCB altta."""
    bl, bh = BODY_L * PX, BODY_H * PX
    x_front = CX - bl / 2
    x_rear = x_front + bl
    y_top = 34.0
    y_pcb = y_top + bh

    d.label(x_front - 4, 15, 92, 14, '◂ eşleşme yüzü', 9, 'left', color=GRAY)
    d.label(x_rear - 88, 15, 92, 14, 'arka kapak ▸', 9, 'right', color=GRAY)

    # Metal gövde profili
    d.rect(x_front, y_top, bl, bh, LIGHT)
    # Arka metal kapak çizgisi ve yan kilitleme pencereleri
    x_cap = x_rear - 22
    line(d, (x_cap, y_top), (x_cap, y_pcb))
    d.rect(x_cap - 15, y_top + 14, 10, 10, '#ffffff')
    d.rect(x_cap - 15, y_pcb - 24, 10, 10, '#ffffff')
    d.circle(x_rear - 11, y_top + 18, 5, '#ffffff')
    d.circle(x_rear - 11, y_pcb - 18, 5, '#ffffff')
    d.rect(x_rear - 15, y_top + bh / 2 - 5, 8, 10, '#ffffff')
    # Üst yan metal birleşim keneti
    d.path([(x_front + 4, y_top), (x_front + 20, y_top + 16), (x_front + 54, y_top + 16),
            (x_front + 60, y_top + 11), (x_front + 68, y_top + 16), (x_cap, y_top + 16)])

    # Şasi bacağı ve iki sinyal pin sırası
    x_sh = x_front + FRONT_TO_SH * PX
    x_pf = x_sh + SH_TO_PFRONT * PX
    x_pr = x_sh + SH_TO_PREAR * PX
    sh_tip_y = y_pcb + SH_L * PX
    pin_tip_y = y_pcb + PIN_L * PX

    d.path([(x_sh - 7, y_pcb), (x_sh + 7, y_pcb), (x_sh + 5, sh_tip_y), (x_sh - 5, sh_tip_y)], METAL, True)
    d.rect(x_pf - 2.5, y_pcb, 5, PIN_L * PX, METAL)
    d.rect(x_pr - 2.5, y_pcb, 5, PIN_L * PX, METAL)

    # 6 port aşağıya (düz: SH2, 4 GND, 1 VBUS; kesikli: SH1, 3 D+, 2 D−)
    y_port = 190
    items = [
        ('SH2', x_sh, sh_tip_y, CX - 120, 158, False),
        ('SH1', x_sh, sh_tip_y, CX - 72, 165, True),
        ('4 GND', x_pf, pin_tip_y, CX - 24, 171, False),
        ('3 D+', x_pf, pin_tip_y, CX + 24, 176, True),
        ('1 VBUS', x_pr, pin_tip_y, CX + 72, 169, False),
        ('2 D−', x_pr, pin_tip_y, CX + 120, 162, True),
    ]
    for key, ax, ay, bx, yb, dashed in items:
        _fan_lead(d, key, ax, ay, bx, y_port, yb, 'south', dashed=dashed)
        d.label(bx - 23, y_port + 8, 46, 13, key, 9, color=GRAY if dashed else INK, bold=(key == '1 VBUS'))

    d.label(8, 215, W - 16, 14, 'Sağdan bakış (SH2 / Pin 1–4 tarafı) · düz: ön · kesikli: arka', 9, color=GRAY)


def alt(d):
    """Alt görünüş: pin / lehim tarafından bakış (sol–sağ aynalı), ağız altta."""
    bw, bl = BODY_W * PX, BODY_L * PX
    y_rear = 62.0
    y_front = y_rear + bl
    y_sh = y_front - FRONT_TO_SH * PX
    y_pf = y_sh - SH_TO_PFRONT * PX
    y_pr = y_sh - SH_TO_PREAR * PX
    dx = (PIN_DX / 2) * PX

    # Metal çerçeve ve beyaz plastik taban (KLS alt görünüşüne göre)
    d.rect(CX - bw / 2, y_rear, bw, bl, LIGHT)
    d.rect(CX - bw / 2 + 5, y_rear + 4, bw - 10, bl - 8, '#ffffff')
    # Alt metal kapak şeritleri (ağız tarafından pin bölgesine doğru)
    d.rect(CX - 3.5, y_pf + 12, 7, y_front - y_pf - 22, LIGHT)
    for sgn in (-1, 1):
        d.rect(CX + sgn * 28 - 5, y_sh + 14, 10, y_front - y_sh - 24, LIGHT)

    # 4 sinyal pini deliği / ucu (alttan bakış -> sol–sağ aynalı!)
    # Arka sıra: 1 VBUS (sol), 2 D− (sağ); Ön sıra: 4 GND (sol), 3 D+ (sağ)
    for px, py in ((CX - dx, y_pr), (CX + dx, y_pr), (CX - dx, y_pf), (CX + dx, y_pf)):
        d.circle(px, py, 9, METAL)
        d.circle(px, py, 4, '#ffffff')

    # Pin 1 üçgen işareti (sol-arka pin!)
    d.marker(CX - dx - 13, y_pr, down=False)

    # 2 şasi deliği (Ø2,30 mm; alttan bakışta SH2 solda, SH1 sağda)
    sh_d = 2.30 * PX
    for sgn in (-1, 1):
        d.circle(CX + sgn * SH_X * PX, y_sh, sh_d, METAL)
        d.circle(CX + sgn * SH_X * PX, y_sh, sh_d * 0.55, '#ffffff')

    # Arka sıra (1 VBUS sol, 2 D− sağ) kuzeye
    _fan_lead(d, '1 VBUS', CX - dx, y_pr - 4.5, CX - 38, 33, 50, 'north')
    d.label(CX - 38 - 25, 10, 50, 14, '1 VBUS', 9, bold=True)
    _fan_lead(d, '2 D−', CX + dx, y_pr - 4.5, CX + 38, 33, 50, 'north')
    d.label(CX + 38 - 25, 10, 50, 14, '2 D−', 9)

    # Ön sıra (4 GND sola, 3 D+ sağa) + şasi (SH2 sola, SH1 sağa)
    _side_lead(d, '4 GND', CX - dx - 4.5, y_pf, CX - 92, 84, CX - 68, 'west')
    d.label(CX - 110, 64, 42, 14, '4 GND', 9)
    _side_lead(d, '3 D+', CX + dx + 4.5, y_pf, CX + 92, 84, CX + 68, 'east')
    d.label(CX + 68, 64, 42, 14, '3 D+', 9)

    _side_lead(d, 'SH2', CX - SH_X * PX - sh_d / 2, y_sh, CX - 92, 124, CX - 72, 'west')
    d.label(CX - 108, 132, 36, 13, 'SH2', 9)
    _side_lead(d, 'SH1', CX + SH_X * PX + sh_d / 2, y_sh, CX + 92, 124, CX + 72, 'east')
    d.label(CX + 72, 132, 36, 13, 'SH1', 9)

    d.label(CX - 48, y_front + 3, 96, 13, '▾ eşleşme yüzü', 8, color=GRAY)
    d.label(8, 215, W - 16, 14, 'Alttan bakış (lehim tarafı, aynalı) · 2,5×2,0 mm · 12,04 mm', 9, color=GRAY)


def sembol(d):
    """Bağlantı sembolü: 4 USB sinyali solda, şasi (SH1, SH2) sağda."""
    bx, by, bw, bh = 74, 14, 188, 178
    d.rect(bx, by, bw, bh, LIGHT)
    d.label(bx + 2, by + 6, bw - 4, 18, 'L-KLS1-151-W', 12, bold=True)
    d.label(bx + 2, by + 24, bw - 4, 14, 'USB 2.0 Tip-B Dişi · 90° Yatay', 9, color=GRAY)

    sig_ys = (72, 100, 128, 156)
    for key, y in zip(('1 VBUS', '2 D−', '3 D+', '4 GND'), sig_ys):
        stub(d, bx, y, key, False)
        d.label(bx + 6, y - 7, 68, 14, key, 10, 'left', bold=(key == '1 VBUS'))

    sh_ys = (90, 144)
    for key, y in zip(('SH1', 'SH2'), sh_ys):
        stub(d, bx + bw, y, key, True)
        d.label(bx + bw - 54, y - 16, 48, 13, key, 10, 'right')
        line(d, (bx + bw - 62, y), (bx + bw, y))
    dline(d, bx + bw - 62, sh_ys[0], sh_ys[1])
    earth(d, bx + bw - 62, sh_ys[1])

    d.label(bx + 2, by + bh - 16, bw - 4, 13, 'SH1–SH2 metal kılıfa bağlıdır', 8, color=GRAY)


PARCA = dict(
    brand='KLS',
    part='L-KLS1-151-W',
    desc='USB 2.0 Tip-B dişi konnektör · 90° yatay THT · beyaz izolatör · 12,2 × 10,9 × 16,6 mm',
    source=SRC,
    source_label='Üretici teknik çizimi (KLS L-KLS1-151-x)',
    note=('Ölçüler KLS 2026 Rev V1 çiziminden (12,20×10,85×16,60 mm; şasi–ön pin 2,50 mm, 2018 çizimi ve '
          'Same Sky UJ2-BH-TH 2,71 mm). Pin numaraları KLS katalog (Piekarz) ve Same Sky UJ2-BH-TH ile doğrulandı. '
          'SH1/SH2 şasi adlandırması önden bakışta sol/sağ konumuna göredir.'),
    pins=PINS,
    w=W,
    views=[
        ('Ön görünüş', 232, on),
        ('Üst görünüş', 232, ust),
        ('Yan görünüş', 232, yan),
        ('Alt görünüş', 232, alt),
        ('Bağlantı sembolü', 206, sembol),
    ],
)
