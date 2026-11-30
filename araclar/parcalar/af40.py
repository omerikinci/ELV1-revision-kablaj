"""Karaköy Elektronik AF40 — 16 mm çıkık kafa, vida bacaklı metal yaylı buton (GQ16H-10 eşdeğeri)."""
import math
from ortak import INK, LIGHT, METAL, GRAY, port, lead, stub, line, drect, screw, dot

PX = 6.0  # px/mm — tüm fiziksel görünüşlerde ortak ölçek
CX = 158.0

# ONPOW GQ16H-10 teknik çizimi (https://www.pollin.de/productdownloads/D421297D.PDF)
# ve GQ16 kataloğu (https://ntcontact.ru/wp-content/uploads/2023/01/gq16-bez-podsvetki.pdf)
BEZEL_D = 18.0       # dış çerçeve çapı (mm)
BTN_D = 11.8         # çıkık buton kafa çapı (mm)
THREAD_D = 16.0      # M16x1 gövde çapı (mm)
NUT_CORNER = 21.8    # altıgen somun köşeden köşeye (mm)
HEAD_H = 3.1         # panel önünden buton tepesine yükseklik (mm)
BEZEL_H = 1.5        # çerçeve yüksekliği (mm)
THREAD_L = 13.5      # panel arkasından dişli gövde boyu (mm)
DEPTH_MAX = 23.0     # panel arkasından toplam derinlik (maks., mm)
TERM_PITCH = 6.2     # iki vida terminali merkez aralığı (mm)
BASE_D = 13.4        # arka PBT yalıtım tabanı çapı (fotoğraf/çizimden)


def _hex_points(cx, cy, corner_d):
    """Köşeden köşeye çapı corner_d olan yatay tabanlı altıgen somun noktaları."""
    r = corner_d * PX / 2
    return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
            for a in (0, 60, 120, 180, 240, 300)]


def on(d):
    """Ön görünüş (panel yüzü) — arkadaki vida terminalleri kesikli ve aynalı (2 sol, 1 sağ)."""
    cy = 92.0
    # Arkadaki altıgen somun ve gövde izi
    d.path(_hex_points(CX, cy, NUT_CORNER), LIGHT, True)
    # Ø18 mm metal çerçeve ve pah halkası
    d.circle(CX, cy, BEZEL_D * PX, LIGHT)
    d.circle(CX, cy, 15.2 * PX, '#ffffff')
    # Ø11,8 mm çıkık metal buton kafası
    d.circle(CX, cy, BTN_D * PX, LIGHT)
    d.circle(CX, cy, 10.0 * PX, '#ffffff')
    # Arkadaki 2 vida terminali (önden bakışta sol=2, sağ=1)
    dx = TERM_PITCH * PX / 2
    py = 182.0
    for key, sx in (('2', -dx), ('1', dx)):
        x = CX + sx
        drect(d, x - 9, cy - 11, 18, 22)
        lead(d, key, (x, cy + 11), (x, py), 'south', dashed=True)
        d.label(x - 14, py + 8, 28, 13, key, 10, bold=True)
    d.label(24, 206, 268, 14, 'Önden bakış (panel yüzü) · kesikli: arka terminaller', 9, color=GRAY)


def arka(d):
    """Arka görünüş (terminal tarafı) — 1 solda, 2 sağda."""
    cy = 92.0
    # Altıgen somun (21,8 mm köşeden köşeye) ve M16 dişli gövde
    d.path(_hex_points(CX, cy, NUT_CORNER), LIGHT, True)
    d.circle(CX, cy, THREAD_D * PX, '#ffffff')
    d.circle(CX, cy, BASE_D * PX, LIGHT)
    # Orta yalıtım perdesi (PBT ayırıcı)
    d.rect(CX - 3, cy - 26, 6, 52, '#ffffff')
    # İki vida klemensi (6,2 mm merkez aralıklı)
    dx = TERM_PITCH * PX / 2
    py = 182.0
    for key, sx in (('1', -dx), ('2', dx)):
        x = CX + sx
        d.rect(x - 11, cy - 16, 22, 32, '#ffffff')
        screw(d, x, cy, 18)
        lead(d, key, (x, cy + 16), (x, py), 'south')
        d.label(x - 14, py + 8, 28, 13, key, 10, bold=True)
    d.label(24, 206, 268, 14, 'Arkadan bakış (terminal tarafı) · 6,2 mm vida aralığı', 9, color=GRAY)


def yan(d):
    """Yan görünüş — buton kafası üstte, arka görünüşle aynı yön (1 sol, 2 sağ)."""
    yp = 46.0  # panel ön yüzü referans çizgisi
    # Çıkık metal buton kafası (3,1 mm toplam çıkıntı)
    bw = BTN_D * PX
    d.path([(CX - bw/2, yp - BEZEL_H*PX), (CX - bw/2, yp - (HEAD_H - 0.5)*PX),
            (CX - bw/2 + 3, yp - HEAD_H*PX), (CX + bw/2 - 3, yp - HEAD_H*PX),
            (CX + bw/2, yp - (HEAD_H - 0.5)*PX), (CX + bw/2, yp - BEZEL_H*PX)], LIGHT, True)
    # Ø18 mm pahlı çerçeve (1,5 mm kalınlık)
    fw = BEZEL_D * PX
    d.path([(CX - fw/2, yp), (CX - fw/2, yp - 0.9*PX), (CX - fw/2 + 4, yp - BEZEL_H*PX),
            (CX + fw/2 - 4, yp - BEZEL_H*PX), (CX + fw/2, yp - 0.9*PX), (CX + fw/2, yp)], LIGHT, True)
    # Panel çizgisi ve O-ring conta
    d.label(CX - fw/2 - 58, yp - 7, 44, 14, 'panel', 9, 'right', color=GRAY)
    line(d, (CX - fw/2 - 12, yp), (CX - fw/2 - 2, yp))
    d.rect(CX - 16.8*PX/2, yp, 16.8*PX, 1.4*PX, '#ffffff', extra='rounded=1;arcSize=50;')
    # M16x1 dişli metal gövde (13,5 mm)
    tw = THREAD_D * PX
    y_body_end = yp + THREAD_L * PX
    d.rect(CX - tw/2, yp + 1.4*PX, tw, (THREAD_L - 1.4)*PX, LIGHT)
    for mm in (2.5, 4.0, 5.5, 7.0, 8.5, 10.0, 11.5, 12.7):
        y = yp + mm * PX
        line(d, (CX - tw/2, y), (CX + tw/2, y))
    # Altıgen montaj somunu (21,8 mm köşeden köşeye, 3 yüzeyli projeksiyon)
    nw = NUT_CORNER * PX
    yn = yp + 3.2 * PX
    nh = 3.0 * PX
    d.rect(CX - nw/2, yn, nw, nh, '#ffffff')
    for sx in (-nw/4, nw/4):
        line(d, (CX + sx, yn), (CX + sx, yn + nh))
    # Arka PBT yalıtım tabanı ve orta ayırıcı perde
    pw = BASE_D * PX
    y_pbt = y_body_end + 3.8 * PX
    d.rect(CX - pw/2, y_body_end, pw, 3.8*PX, LIGHT)
    d.rect(CX - 3, y_pbt, 6, 3.4*PX, LIGHT)
    # İki vida klemensi (yan kablo giriş deliği + altta sıkma vidası; toplam derinlik 23 mm)
    dx = TERM_PITCH * PX / 2
    y_term_end = yp + DEPTH_MAX * PX
    y_blk_end = y_term_end - 2.3 * PX
    py = y_term_end + 22.0
    for key, sx in (('1', -dx), ('2', dx)):
        x = CX + sx
        d.rect(x - 10, y_pbt, 20, y_blk_end - y_pbt, METAL)
        d.circle(x, (y_pbt + y_blk_end)/2, 10, '#ffffff')
        d.rect(x - 8, y_blk_end, 16, y_term_end - y_blk_end, METAL, extra='rounded=1;arcSize=40;')
        line(d, (x, y_blk_end + 4), (x, y_term_end))
        lead(d, key, (x, y_term_end), (x, py), 'south')
        d.label(x - 14, py + 8, 28, 13, key, 10, bold=True)
    d.label(16, py + 24, 284, 14, 'Yan görünüş · 1 sol, 2 sağ · M16×1, maks. 23 mm derinlik', 9, color=GRAY)


def sembol(d):
    """Bağlantı sembolü — 1NO (SPST-NO) yaylı buton."""
    d.rect(60, 18, 196, 152, LIGHT)
    d.label(62, 24, 192, 18, 'AF40', 12, bold=True)
    d.label(62, 42, 192, 14, '1NO yaylı buton · SPST-NO', 9, color=GRAY)
    y = 104
    stub(d, 60, y, '1', False)
    stub(d, 256, y, '2', True)
    d.label(66, y - 16, 28, 13, '1', 10, 'left', True)
    d.label(222, y - 16, 28, 13, '2', 10, 'right', True)
    # Sol ve sağ bağlantı hatları + açık kontak noktaları (çift kesmeli 1NO)
    line(d, (60, y), (126, y))
    line(d, (190, y), (256, y))
    d.circle(126, y, 7, '#ffffff')
    d.circle(190, y, 7, '#ffffff')
    # Normalde açık hareketli köprü ve buton iticisi
    line(d, (124, y - 16), (192, y - 16))
    line(d, (158, y - 16), (158, y - 34))
    d.path([(144, y - 30), (144, y - 34), (172, y - 34), (172, y - 30)])
    d.label(62, 146, 192, 14, 'Basılı tutunca 1–2 kapanır (anlık)', 9, color=GRAY)


PARCA = dict(
    brand='Karaköy Elektronik',
    part='AF40',
    desc='16 mm çıkık kafa metal yaylı buton · 1NO (SPST-NO) · 2 vida terminal · Ø16 mm panel deliği',
    source='https://www.pollin.de/productdownloads/D421297D.PDF',
    source_label='Eşdeğer üretici teknik çizimi (ONPOW GQ16H-10)',
    note='Ölçüler AF40 (karakoyelektronik.com/urun/af40) ile eşleşen ONPOW GQ16H-10 çiziminden (Ø16+0,2 mm panel deliği, maks. 6 mm panel, M16×1, 6,2 mm vida aralığı) alındı. Kutupsuz 1NO yaylı buton; 1–2 uçları yer değiştirebilir, süreklilik ölçümüyle doğrula.',
    pins=('1', '2'),
    views=[
        ('Ön görünüş', 228, on),
        ('Arka görünüş', 228, arka),
        ('Yan görünüş', 248, yan),
        ('Bağlantı sembolü', 188, sembol),
    ],
)
