"""Robiz RBZ.100.157 — Panel tipi çift 4 mm dişi banana soket terminali (kırmızı + / siyah −).

Kaynak: https://robiz.net/bananaplug (ürün açıklaması ve ölçü fotoğrafları).
Tek ölçek: PX = 4.0 px/mm.
"""
import math
from ortak import INK, LIGHT, METAL, GRAY, port, lead, stub, line

PX = 4.0
CX = 158
PITCH = 19.0   # mm (sayfa metni 19 mm / standart 3/4" çift banana adımı; fotoğrafta 19,5 mm)
BASE_W = 34.5  # mm
BASE_H = 15.0  # mm
CAP_R = 13.1 / 2   # mm (altıgen başlık köşeden köşeye ~13,1 mm)
COLLAR_D = 14.3    # mm (yuvarlak yaka çapı)
BORE_D = 4.0       # mm (4 mm banana fiş deliği)
RIM_D = 6.6        # mm (altın kaplama metal soket ağzı)
NUT_AF = 8.0       # mm (M5 altıgen somun anahtar ağzı)
NUT_R = NUT_AF / math.sqrt(3)  # köşeden köşeye yarıçap (~4,62 mm)
WASHER_D = 10.8    # mm (pul dış çapı; M5 somun köşesinden ~9,2 mm daha geniş)
STUD_D = 4.6       # mm (M5 saplama diş çapı; fotoğrafta 4,6 mm)


def _hex_pts(cx, cy, r, flat_top=True):
    a0 = 0 if flat_top else math.pi / 6
    return [(cx + r * math.cos(a0 + k * math.pi / 3),
             cy + r * math.sin(a0 + k * math.pi / 3)) for k in range(6)]


def on_gorunus(d):
    """Önden bakış · panel ön yüzü · 4 mm banana soketler (− solda, + sağda)."""
    cy = 104
    bw, bh = BASE_W * PX, BASE_H * PX
    # Siyah tek parça taban (stadyum formu)
    d.rect(CX - bw / 2, cy - bh / 2, bw, bh, LIGHT, extra='rounded=1;arcSize=50;')

    for key, sign, renk in (('−', -1, 'siyah'), ('+', 1, 'kırmızı')):
        x = CX + sign * (PITCH / 2) * PX
        # Yuvarlak başlık yakası + altıgen yalıtım başlığı
        d.circle(x, cy, COLLAR_D * PX, LIGHT)
        d.path(_hex_pts(x, cy, CAP_R * PX, flat_top=True), LIGHT, True)
        # 4 mm altın kaplama dişi soket
        d.circle(x, cy, RIM_D * PX, METAL)
        d.circle(x, cy, BORE_D * PX, '#ffffff')
        # Gövde dışına uzanan uç ve port (kuzey)
        lead(d, key, (x, cy - (BORE_D / 2) * PX), (x, 22), 'north')
        d.label(x + 8, 15, 22, 14, key, 11, 'left', True)
        d.label(x - 24, cy + bh / 2 + 6, 48, 13, renk, 9, color=GRAY)

    d.label(18, 166, 280, 14, 'Önden bakış · 4 mm banana soket yüzü (19 mm adım)', 9, color=GRAY)


def arka_gorunus(d):
    """Arkadan bakış · M5 vidalı saplamalar (+ solda, − sağda; ön görünüşün aynası)."""
    cy = 104
    bw, bh = BASE_W * PX, BASE_H * PX
    d.rect(CX - bw / 2, cy - bh / 2, bw, bh, LIGHT, extra='rounded=1;arcSize=50;')

    for key, sign, renk in (('+', -1, 'kırmızı'), ('−', 1, 'siyah')):
        x = CX + sign * (PITCH / 2) * PX
        # Pul + M5 altıgen somun + dolu pirinç saplama ve lehim ucu
        d.circle(x, cy, WASHER_D * PX, METAL)
        d.path(_hex_pts(x, cy, NUT_R * PX, flat_top=True), LIGHT, True)
        d.circle(x, cy, STUD_D * PX, METAL)
        d.circle(x, cy, 2.8 * PX, LIGHT)
        lead(d, key, (x, cy - (STUD_D / 2) * PX), (x, 22), 'north')
        d.label(x + 8, 15, 22, 14, key, 11, 'left', True)
        d.label(x - 24, cy + bh / 2 + 6, 48, 13, renk, 9, color=GRAY)

    d.label(18, 166, 280, 14, 'Arkadan bakış · M5 saplama tarafı (+ solda, − sağda)', 9, color=GRAY)


def ust_gorunus(d):
    """Üstten profil · soket başlıkları yukarıda, M5 saplamalar aşağıda (+ solda, − sağda)."""
    y0 = 24.0  # ön başlık ucu (z = 0 mm)
    Z = lambda mm: y0 + mm * PX

    # Yön ipuçları
    d.label(CX - (BASE_W / 2) * PX, 4, 86, 14, '◂ + (kırmızı)', 9, 'left', color=GRAY)
    d.label(CX + (BASE_W / 2) * PX - 86, 4, 86, 14, '− (siyah) ▸', 9, 'right', color=GRAY)

    # İki başlık (z = 0 .. 16.5 mm: altıgen başlık + yuvarlak yaka)
    for sign in (-1, 1):
        x = CX + sign * (PITCH / 2) * PX
        hw = (13.1 / 2) * PX
        cw = (COLLAR_D / 2) * PX
        # Altıgen başlık (ön uç hafif pahlı)
        d.path([
            (x - hw + 3, Z(0)), (x + hw - 3, Z(0)),
            (x + hw, Z(1.2)), (x + hw, Z(10.3)),
            (x - hw, Z(10.3)), (x - hw, Z(1.2)),
        ], LIGHT, True)
        # Altıgen yüzey çizgileri
        for fx in (-hw * 0.48, hw * 0.48):
            line(d, (x + fx, Z(0.8)), (x + fx, Z(10.3)))
        # Yuvarlak yaka
        d.rect(x - cw, Z(10.3), cw * 2, (16.5 - 10.3) * PX, LIGHT)

    # İki parçalı siyah plastik panel tabanı (z = 16.5 .. 27.0 mm)
    bw = BASE_W * PX
    d.rect(CX - bw / 2, Z(16.5), bw, 5.0 * PX, LIGHT, extra='rounded=1;arcSize=18;')
    d.rect(CX - bw / 2, Z(22.0), bw, 5.0 * PX, LIGHT, extra='rounded=1;arcSize=18;')
    # Panel düzlemi işareti (iki taban yarısı arası, z = 21.75 mm)
    py = Z(21.75)
    d.label(CX - bw / 2 - 58, py - 7, 44, 14, 'panel', 9, 'right', color=GRAY)
    line(d, (CX - bw / 2 - 12, py), (CX - bw / 2 - 2, py))

    # Arka M5 saplamalar, pullar, çift somun ve lehim ucu (z = 27.0 .. 40.5 mm)
    for key, sign in (('+', -1), ('−', 1)):
        x = CX + sign * (PITCH / 2) * PX
        ww = (WASHER_D / 2) * PX
        nw = (8.8 / 2) * PX
        sw = (STUD_D / 2) * PX
        # Düz + tırtıllı pul yığını (27.0 .. 29.8 mm)
        d.rect(x - ww, Z(27.0), ww * 2, 1.4 * PX, METAL)
        d.rect(x - ww * 0.92, Z(28.4), ww * 1.84, 1.4 * PX, METAL)
        # İki adet M5 altıgen somun (29.8 .. 32.6 ve 32.6 .. 35.4 mm)
        for z_nut in (29.8, 32.6):
            d.rect(x - nw, Z(z_nut), nw * 2, 2.8 * PX, METAL)
            for fx in (-nw * 0.48, nw * 0.48):
                line(d, (x + fx, Z(z_nut)), (x + fx, Z(z_nut + 2.8)))
        # Açık M5 dişli saplama (35.4 .. 38.2 mm)
        d.rect(x - sw, Z(35.4), sw * 2, 2.8 * PX, METAL)
        for zt in (36.1, 36.8, 37.5):
            line(d, (x - sw, Z(zt)), (x + sw, Z(zt)))
        # Oluklu lehim ucu (38.2 .. 40.5 mm)
        d.path([
            (x - 1.2 * PX, Z(38.2)), (x + 1.2 * PX, Z(38.2)),
            (x + 1.2 * PX, Z(39.4)), (x + 1.6 * PX, Z(39.4)),
            (x + 1.6 * PX, Z(40.5)), (x - 1.6 * PX, Z(40.5)),
            (x - 1.6 * PX, Z(39.4)), (x - 1.2 * PX, Z(39.4)),
        ], METAL, True)
        # Gövde dışına uzanan uç ve port (güney)
        lead(d, key, (x, Z(40.5)), (x, Z(40.5) + 18), 'south')
        d.label(x - 16, Z(40.5) + 25, 32, 14, key, 11, bold=True)


def sembol(d):
    """Bağlantı sembolü · 2× 4 mm dişi banana soket."""
    d.rect(60, 18, 196, 134, LIGHT)
    d.label(62, 24, 192, 18, 'RBZ.100.157', 12, bold=True)
    d.label(62, 42, 192, 14, '2× 4 mm dişi banana · M5', 9, color=GRAY)
    for key, renk, y in (('+', 'kırmızı', 82), ('−', 'siyah', 114)):
        # Dişi soket sembolü (açık halka)
        d.circle(86, y, 12, '#ffffff')
        d.circle(86, y, 5, METAL)
        line(d, (92, y), (256, y))
        stub(d, 256, y, key, True)
        d.label(182, y - 16, 70, 14, f'{renk}  {key}', 10, 'right', True)
    d.label(62, 134, 192, 14, '19 mm adım · panel montaj', 9, color=GRAY)


PARCA = dict(
    brand='Robiz',
    part='RBZ.100.157',
    desc='Panel tipi çift 4 mm dişi banana soket terminali · kırmızı (+) / siyah (−) · 19 mm adım · M5 saplama',
    source='https://robiz.net/bananaplug',
    source_label='Ürün sayfası ve ölçü fotoğrafları',
    note='Ölçüler ürün sayfası ve ölçü fotoğrafından alındı (40,5×34,5×15 mm; taban 27 mm). Sayfa metni 19 mm / M5, fotoğraf 19,5 mm / 4,6 mm verir; gövde simetriktir, kutup tarafı montaja göre değişebilir.',
    pins=('+', '−'),
    views=[
        ('Ön görünüş', 186, on_gorunus),
        ('Arka görünüş', 186, arka_gorunus),
        ('Üst görünüş', 230, ust_gorunus),
        ('Bağlantı sembolü', 164, sembol),
    ],
)
