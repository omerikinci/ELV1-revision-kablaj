"""KLS Electronic L-KLS4-EC1101S-5A-L15-5 — 11 mm basmalı anahtarlı döner enkoder (THT).

Kaynaklar:
- Üretici veri sayfası (KLS4-EC1101S): http://www.kosmodrom.com.ua/pdf/KLS4-EC1101S.pdf
  (gövde 11,7×12,0×4,5 mm; PCB ayakları 3,5 mm; pin A-C-B 2,5 mm adım, merkezden 7,5 mm;
   anahtar pinleri D-E 5,0 mm adım, merkezden 7,0 mm; montaj tırnakları 12,5 mm aralık, 1,5×2,6 mm;
   burç Ø7 mm LB=7 mm; mil Ø6 mm, düz yüzey 4,5 mm)
- Özdisan ürün sayfası (L-KLS4-EC1101S-5A-L15.5):
  https://www.ozdisan.com/p/enkoderler-532/kls-electronic-l-kls4-ec1101s-5a-l15-5-491292?tab=productDetails
  ve Halltronics çapraz doğrulama (L1=15 mm, l=5 mm):
  https://halltronics.com/product/motion-control-sensors/HT232528/l-kls4-ec1101s-5a-l15-5
"""
import math
from ortak import INK, LIGHT, METAL, GRAY, port, lead, stub, line, dline, drect, dot

PX = 7.0   # px/mm — tüm fiziksel görünüşlerde ortak ölçek
CX = 158   # 316 px grup genişliğinin yatay merkezi

# Temel ölçüler (mm, KLS4-EC1101S teknik çiziminden)
BODY_W, BODY_D, BODY_H = 11.7, 12.0, 4.5
LUG_SPAN, LUG_W, LUG_D, PIN_L = 12.5, 1.5, 2.6, 3.5
SW_Y, ENC_Y = 7.0, 7.5           # mil merkezinden D-E ve A-C-B pin sıralarına mesafe
BUSH_D, BUSH_L = 7.0, 7.0        # M7 burç çapı ve boyu (LB)
SHAFT_D, FLAT_H = 6.0, 4.5       # mil çapı ve düz yüzey kalınlığı
SHAFT_L1, FLAT_L = 15.0, 5.0     # L15.5 varyantı: toplam mil+burç boyu 15 mm, düz boy 5 mm


def _dshaft_top(d, cx, cy, r, flat_cut):
    """Üst görünüşte D-kesitli mil profili (düz kenar yukarı, D-E tarafında)."""
    # Düz kenar y = cy - (r - flat_cut); yay noktaları
    dy = -(r - flat_cut)
    dx = math.sqrt(max(r*r - dy*dy, 0.1))
    a_right = math.atan2(dy, dx)
    a_left = math.atan2(dy, -dx)
    # a_right'tan saat yönünde (y artarak) a_left'e kadar çember yayı
    if a_left < a_right:
        a_left += 2*math.pi
    pts = []
    n = 24
    for i in range(n + 1):
        a = a_right + (a_left - a_right) * i / n
        pts.append((round(cx + r*math.cos(a), 1), round(cy + r*math.sin(a), 1)))
    d.path(pts, '#ffffff', True)


def _body_plan(d, cy, bottom=False):
    """Üst veya alt görünüş için ortak 11,7×12,0 mm gövde ve mekanik yan tırnaklar."""
    bw, bd = BODY_W*PX, BODY_D*PX
    x0, y0 = CX - bw/2, cy - bd/2
    # Gövde dış dikdörtgeni (köşeleri hafif pahlı metal şasi)
    d.rect(x0, y0, bw, bd, LIGHT, extra='rounded=1;arcSize=8;')
    # Yan mekanik montaj tırnakları (elektriksel terminal değil, 12,5 mm eksen arası)
    lh = LUG_D*PX
    lw = LUG_W*PX
    for s in (-1, 1):
        lx = CX + s*(LUG_SPAN/2)*PX
        if bottom:
            # PCB alt bakışında 1,5 × 2,6 mm tırnak kesiti tam konumunda
            d.rect(lx - lw/2, cy - lh/2, lw, lh, METAL)
        else:
            # Üst bakışta gövde kenarından dışarı taşan tırnak kulağı
            ox = CX + s*(bw/2)
            rx = ox if s > 0 else ox - 6
            d.rect(rx, cy - lh/2, 6, lh, METAL)
            d.rect(lx - lw/2, cy - lh/2, lw, lh, METAL)
    # İç metal kapak kenar çizgisi
    d.rect(x0 + 5, y0 + 5, bw - 10, bd - 10, '#ffffff' if not bottom else LIGHT, extra='rounded=1;arcSize=6;')


def ust(d):
    """Üst görünüş: mil tarafından bakış (üstte D–E anahtar, altta A–C–B enkoder)."""
    cy = 108
    _body_plan(d, cy, bottom=False)
    # M7 burç dış halkası ve diş çemberi
    d.circle(CX, cy, BUSH_D*PX, LIGHT)
    d.circle(CX, cy, (BUSH_D - 0.8)*PX, '#ffffff')
    # Ø6 mm mil ve üstte (D-E tarafında) 4,5 mm D-düzlüğü
    r = (SHAFT_D/2)*PX
    _dshaft_top(d, CX, cy, r, (SHAFT_D - FLAT_H)*PX)
    # C1 pah çizgisi (iç D-yay ipucu)
    d.circle(CX, cy, (SHAFT_D - 1.6)*PX, '#ffffff')
    # Düz kenarı üstte yeniden çiz (C1 iç çemberi kapatmasın)
    _dshaft_top(d, CX, cy, r, (SHAFT_D - FLAT_H)*PX)
    # Merkez eksen artısı
    line(d, (CX - 6, cy), (CX + 6, cy))
    line(d, (CX, cy - 6), (CX, cy + 6))

    # Anahtar pinleri D (sol) ve E (sağ): merkezden 7,0 mm yukarıda, 5,0 mm aralıklı
    y_sw = cy - SW_Y*PX
    for key, dx_mm in (('D', -2.5), ('E', 2.5)):
        px = CX + dx_mm*PX
        d.rect(px - 3, y_sw - 2, 6, 7, METAL)
        lead(d, key, (px, y_sw - 2), (px, 32), 'north')
        d.label(px - 12, 10, 24, 14, key, 10, bold=True)

    # Enkoder pinleri A (sol), C (orta), B (sağ): merkezden 7,5 mm aşağıda, 2,5 mm aralıklı
    y_enc = cy + ENC_Y*PX
    for key, dx_mm, px_port in (('A', -2.5, CX - 28), ('C', 0.0, CX), ('B', 2.5, CX + 28)):
        px = CX + dx_mm*PX
        d.rect(px - 2.5, y_enc - 5, 5, 7, METAL)
        lead(d, key, (px, y_enc + 2), (px_port, 188), 'south')
        d.label(px_port - 12, 196, 24, 14, key, 10, bold=(key == 'C'))

    d.label(16, 212, 284, 14, 'Mil tarafından bakış · yan tırnaklar mekaniktir', 9, color=GRAY)


def alt(d):
    """Alt görünüş: PCB / pin tarafından bakış (sol–sağ aynalı: üstte E–D, altta B–C–A)."""
    cy = 108
    _body_plan(d, cy, bottom=True)
    # Arka taraftaki burç ve mil konumu kesikli çemberle
    bd = BUSH_D*PX
    d.cell(CX - bd/2, cy - bd/2, bd, bd,
           f'ellipse;fillColor=none;strokeColor={GRAY};dashed=1;dashPattern=3 2;')
    # Gövde içindeki plastik taban dikdörtgeni (9,2 mm genişlik ipucu)
    d.rect(CX - 4.6*PX, cy - 4.8*PX, 9.2*PX, 9.6*PX, '#ffffff')
    # Merkez eksen artısı
    line(d, (CX - 5, cy), (CX + 5, cy))
    line(d, (CX, cy - 5), (CX, cy + 5))

    # Anahtar pinleri (aynalı): sol E, sağ D (merkezden 7,0 mm yukarıda)
    y_sw = cy - SW_Y*PX
    for key, dx_mm in (('E', -2.5), ('D', 2.5)):
        px = CX + dx_mm*PX
        d.circle(px, y_sw, 7, METAL)
        lead(d, key, (px, y_sw - 3.5), (px, 32), 'north')
        d.label(px - 12, 10, 24, 14, key, 10, bold=True)

    # Enkoder pinleri (aynalı): sol B, orta C, sağ A (merkezden 7,5 mm aşağıda)
    y_enc = cy + ENC_Y*PX
    for key, dx_mm, px_port in (('B', -2.5, CX - 28), ('C', 0.0, CX), ('A', 2.5, CX + 28)):
        px = CX + dx_mm*PX
        d.circle(px, y_enc, 7, METAL)
        lead(d, key, (px, y_enc + 3.5), (px_port, 188), 'south')
        d.label(px_port - 12, 196, 24, 14, key, 10, bold=(key == 'C'))

    d.label(16, 212, 284, 14, 'Alttan (PCB) bakış · 5 × Ø1 mm delik · A–C–B 2,5 mm adım', 9, color=GRAY)


def on(d):
    """Ön görünüş: A–C–B enkoder pinleri ön yüzde, mil yukarı (L1=15 mm, l=5 mm)."""
    y_tip = 12
    y_flat_end = y_tip + FLAT_L*PX                # 47
    y_bush_top = y_tip + (SHAFT_L1 - BUSH_L)*PX   # 68
    y_body_top = y_tip + SHAFT_L1*PX              # 117
    y_pcb = y_body_top + BODY_H*PX                # 148.5
    y_pin_end = y_pcb + PIN_L*PX                  # 173.0

    # Mil: Ø6 mm, üstte C1 pah (1 mm = 7 px)
    sr = (SHAFT_D/2)*PX
    cham = 1.0*PX
    d.path([(CX - sr + cham, y_tip), (CX + sr - cham, y_tip),
            (CX + sr, y_tip + cham), (CX + sr, y_bush_top),
            (CX - sr, y_bush_top), (CX - sr, y_tip + cham)], METAL, True)
    # D-düzlüğü arka tarafta (D-E yönünde): alt sınır kesikli çizgi ile
    d.path([(CX - sr, y_flat_end), (CX + sr, y_flat_end)])
    d.root[-1].set('style', d.root[-1].get('style') + 'dashed=1;dashPattern=3 2;')

    # M7×0,75 dişli burç (Ø7 × 7 mm)
    br = (BUSH_D/2)*PX
    d.rect(CX - br, y_bush_top, BUSH_D*PX, BUSH_L*PX, LIGHT)
    for k in range(1, 7):
        ty = y_bush_top + k*PX
        line(d, (CX - br + 2, ty), (CX + br - 2, ty))

    # Ana gövde (11,7 × 4,5 mm): üst metal kapak + alt plastik taban
    bw = BODY_W*PX
    d.rect(CX - bw/2, y_body_top, bw, BODY_H*PX, LIGHT)
    line(d, (CX - bw/2, y_body_top + 1.5*PX), (CX + bw/2, y_body_top + 1.5*PX))

    # PCB oturma düzlemi göstergesi
    line(d, (CX - bw/2 - 22, y_pcb), (CX - bw/2 - 5, y_pcb))
    d.root[-1].set('style', d.root[-1].get('style') + 'dashed=1;dashPattern=3 2;')
    d.label(CX - bw/2 - 54, y_pcb - 7, 30, 14, 'PCB', 8, 'right', color=GRAY)

    # Yan mekanik montaj tırnakları (port yok!)
    lw = LUG_W*PX
    for s in (-1, 1):
        lx = CX + s*(LUG_SPAN/2)*PX
        d.path([(lx - lw/2, y_body_top + 1.5*PX), (lx + lw/2, y_body_top + 1.5*PX),
                (lx + lw/2, y_pin_end - 3), (lx + lw/2 - 2, y_pin_end),
                (lx - lw/2 + 2, y_pin_end), (lx - lw/2, y_pin_end - 3)], METAL, True)

    # Ön sıradaki A, C, B enkoder pinleri (3,5 mm boy)
    for dx_mm in (-2.5, 0.0, 2.5):
        px = CX + dx_mm*PX
        d.rect(px - 2, y_pcb, 4, PIN_L*PX, METAL)

    # Portlar: gövde ve pin uçlarının altında, 30 px aralıklı (D ve E arkada kesikli)
    # Ön (A, B) ve arka (D, E) yatay kolları farklı y seviyelerinde açılarak çakışmaz ve
    # montaj tırnaklarının altından temizce geçer.
    py = 198
    layout = [
        ('D', CX - 2.5*PX, CX - 60, True,  y_pin_end + 5),
        ('A', CX - 2.5*PX, CX - 30, False, y_pin_end + 11),
        ('C', CX,          CX,      False, y_pin_end),
        ('B', CX + 2.5*PX, CX + 30, False, y_pin_end + 11),
        ('E', CX + 2.5*PX, CX + 60, True,  y_pin_end + 5),
    ]
    for key, sx, tx, behind, jy in layout:
        if jy > y_pin_end:
            line(d, (sx, y_pin_end), (sx, jy))
            if behind:
                d.root[-1].set('style', d.root[-1].get('style') + 'dashed=1;dashPattern=3 2;')
        lead(d, key, (sx, jy), (tx, py), 'south', dashed=behind)
        d.label(tx - 12, py + 7, 24, 14, key, 10,
                bold=(key == 'C'), color=GRAY if behind else INK)

    d.label(16, 220, 284, 14, 'A–C–B yüzünden bakış · düz: ön (A, C, B) · kesikli: arka (D, E)', 9, color=GRAY)


def yan(d):
    """Yan görünüş: sağdan (B–E tarafından) bakış; solda A–C–B (7,5 mm), sağda D–E (7,0 mm)."""
    y_tip = 12
    y_flat_end = y_tip + FLAT_L*PX                # 47
    y_bush_top = y_tip + (SHAFT_L1 - BUSH_L)*PX   # 68
    y_body_top = y_tip + SHAFT_L1*PX              # 117
    y_pcb = y_body_top + BODY_H*PX                # 148.5
    y_pin_end = y_pcb + PIN_L*PX                  # 173.0

    # Mil (Ø6 mm) sağ tarafta (D-E tarafında) 4,5 mm'ye düşen D-düzlüğü ile
    sr = (SHAFT_D/2)*PX
    flat_right = CX - sr + FLAT_H*PX   # soldan 4,5 mm genişlik
    cham = 1.0*PX
    d.path([(CX - sr + cham, y_tip), (flat_right - cham*0.6, y_tip),
            (flat_right, y_tip + cham*0.6), (flat_right, y_flat_end),
            (CX + sr, y_flat_end), (CX + sr, y_bush_top),
            (CX - sr, y_bush_top), (CX - sr, y_tip + cham)], METAL, True)

    # M7 burç (Ø7 × 7 mm)
    br = (BUSH_D/2)*PX
    d.rect(CX - br, y_bush_top, BUSH_D*PX, BUSH_L*PX, LIGHT)
    for k in range(1, 7):
        ty = y_bush_top + k*PX
        line(d, (CX - br + 2, ty), (CX + br - 2, ty))

    # Ana gövde (12,0 × 4,5 mm)
    bd = BODY_D*PX
    d.rect(CX - bd/2, y_body_top, bd, BODY_H*PX, LIGHT)
    line(d, (CX - bd/2, y_body_top + 1.5*PX), (CX + bd/2, y_body_top + 1.5*PX))

    # Merkezdeki yan mekanik montaj tırnağı (2,5 mm genişlik × 3,5 mm boy, port yok!)
    mw = 2.5*PX
    d.path([(CX - mw/2, y_body_top + 1.5*PX), (CX + mw/2, y_body_top + 1.5*PX),
            (CX + mw/2, y_pin_end - 3), (CX + mw/2 - 2, y_pin_end),
            (CX - mw/2 + 2, y_pin_end), (CX - mw/2, y_pin_end - 3)], METAL, True)

    # Sol tarafta (7,5 mm) dışa bükülmüş A-C-B pin ayağı, sağ tarafta (7,0 mm) D-E pin ayağı
    x_enc = CX - ENC_Y*PX
    x_sw = CX + SW_Y*PX
    d.path([(CX - bd/2, y_pcb - 5), (x_enc - 2, y_pcb - 5), (x_enc - 2, y_pin_end),
            (x_enc + 2, y_pin_end), (x_enc + 2, y_pcb - 1), (CX - bd/2, y_pcb - 1)], METAL, True)
    d.path([(CX + bd/2, y_pcb - 5), (x_sw + 2, y_pcb - 5), (x_sw + 2, y_pin_end),
            (x_sw - 2, y_pin_end), (x_sw - 2, y_pcb - 1), (CX + bd/2, y_pcb - 1)], METAL, True)

    # Yön etiketleri (üst köşelerde)
    d.label(20, 12, 82, 14, '◂ A–C–B tarafı', 8, 'left', color=GRAY)
    d.label(214, 12, 82, 14, 'D–E tarafı ▸', 8, 'right', color=GRAY)

    # Portlar (y = 198, sol grup A/C/B 26 px aralıklı, sağ grup E/D 28 px aralıklı)
    py = 198
    for key, tx, behind in (('A', x_enc - 52, True), ('C', x_enc - 26, True), ('B', x_enc, False)):
        lead(d, key, (x_enc, y_pin_end), (tx, py), 'south', dashed=behind)
        d.label(tx - 11, py + 7, 22, 14, key, 10, bold=(key == 'C'), color=GRAY if behind else INK)
    for key, tx, behind in (('E', x_sw, False), ('D', x_sw + 28, True)):
        lead(d, key, (x_sw, y_pin_end), (tx, py), 'south', dashed=behind)
        d.label(tx - 11, py + 7, 22, 14, key, 10, color=GRAY if behind else INK)

    d.label(10, 220, 296, 14, 'Sağdan (B–E) bakış · düz: yakın uçlar (B, E) · kesikli: arkadakiler', 9, color=GRAY)


def sembol(d):
    """Bağlantı sembolü: kuadratür döner enkoder (A, C, B) + basmalı anahtar (D, E)."""
    d.rect(56, 14, 204, 192, LIGHT)
    d.label(58, 20, 200, 18, 'L-KLS4-EC1101S', 12, bold=True)
    d.label(58, 38, 200, 14, '15 darbe / 30 kademe · basmalı anahtar', 9, color=GRAY)

    # Sol uçlar: A, C (ortak), B
    for key, y, tag in (('A', 82, 'A'), ('C', 116, 'C (ortak)'), ('B', 150, 'B')):
        stub(d, 56, y, key, False)
        d.label(61, y - 16, 56, 13, tag, 9, 'left', bold=(key == 'C'))
        line(d, (56, y), (118, y))

    # Enkoder kontak şeması (C ortak kontağından A ve B'ye döner kontaklar)
    dot(d, 118, 116, 3)
    line(d, (118, 116), (138, 116))
    line(d, (138, 92), (138, 140))
    # A ve B kontak daireleri + sürgü çizgileri
    d.circle(118, 82, 6, '#ffffff')
    d.circle(118, 150, 6, '#ffffff')
    line(d, (138, 92), (121, 84))
    line(d, (138, 140), (121, 148))
    d.label(104, 158, 52, 13, 'enkoder', 8, color=GRAY)

    # Mekanik bağlantı çizgisi (enkoder ↔ basmalı anahtar)
    dline(d, 162, 74, 158)

    # Sağ uçlar: D ve E (normalde açık basmalı anahtar)
    for key, y in (('D', 92), ('E', 140)):
        stub(d, 260, y, key, True)
        d.label(228, y - 16, 28, 13, key, 10, 'right')
        line(d, (206, y), (260, y))
        d.circle(206, y, 6, '#ffffff')
    # Anahtar hareketli kolu (normalde açık)
    line(d, (206, 140), (195, 98))
    # Basma oku (soldan sağa anahtar koluna doğru)
    line(d, (162, 118), (196, 118))
    d.path([(192, 114), (199, 118), (192, 122)], INK, True)
    d.label(184, 158, 60, 13, 'anahtar (NO)', 8, color=GRAY)

    d.label(58, 184, 200, 14, 'A–B faz farkı ≥ 0,08T · D–E anlık basmalı', 9, color=GRAY)


PARCA = dict(
    brand='KLS',
    part='L-KLS4-EC1101S-5A-L15-5',
    desc='11 mm artımlı döner enkoder · basmalı anahtarlı · 15 darbe / 30 kademe · THT · L1=15 mm, l=5 mm',
    source='http://www.kosmodrom.com.ua/pdf/KLS4-EC1101S.pdf',
    source_label='Üretici teknik çizimi (KLS4-EC1101S)',
    note=('Pin düzeni KLS4-EC1101S üretici çiziminden: üstte anahtar D–E (5 mm), altta enkoder A–C–B (2,5 mm, C ortak). '
          'Yan tırnaklar (12,5 mm) mekaniktir. Özdisan L15.5 varyantı için L1=15 mm, l=5 mm (LB=7 mm) kullanıldı; burç boyunu parçadan doğrula.'),
    pins=('A', 'C', 'B', 'D', 'E'),
    views=[
        ('Üst görünüş', 228, ust),
        ('Alt görünüş', 228, alt),
        ('Ön görünüş', 234, on),
        ('Yan görünüş', 234, yan),
        ('Bağlantı sembolü', 216, sembol),
    ],
)
