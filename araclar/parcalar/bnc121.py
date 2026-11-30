"""Karaköy Elektronik BNC121 — BNC dişi izoleli şase (panel) konnektörü.

Kaynaklar:
- Ürün sayfası ve fotoğraflar (Karaköy Elektronik BNC121):
  https://www.karakoyelektronik.com/urun/bnc121
- Özdeş yapıdaki izoleli panel BNC dişi üretici teknik çizimi (Amphenol 31-10-RFX):
  https://s3.us-west-2.amazonaws.com/catsy.582/C031-10-RFX.pdf
  (toplam boy 30,0 mm; ön naylon flanş Ø12,7×1,2 mm; beyaz naylon 3/8-24 UNF dişli gövde 9,9 mm,
   D-düzlüğü 8,69 mm; altıgen somun 12,7 mm anahtar ağzı × 4,7 mm; rondela Ø12,7/Ø9,7 mm;
   merkez lehim çanağı Ø2,1 mm / iç Ø1,42 mm + paralel yassı ekran lehim tırnağı;
   önerilen panel kesiti: Ø9,7 × 8,9 mm D-delik, maks. panel kalınlığı 4,7 mm)
- Çapraz kontrol (standart BNC dişi flanş/namlu boyutları, Amphenol KJ-B6351B1-ND3G-50):
  https://docs.rs-online.com/29b4/0900766b80e03198.pdf
"""
import math
from ortak import INK, LIGHT, METAL, GRAY, port, lead, stub, line, drect, dot

PX = 6.5   # px/mm — tüm fiziksel görünüşlerde ortak ölçek
CX = 158   # 316 px grup genişliğinin yatay merkezi

# Temel ölçüler (mm, Amphenol 31-10-RFX çizimi & BNC121 ürün fotoğrafı)
TOTAL_L = 30.0
BARREL_L, BARREL_D = 11.4, 9.6     # ön BNC dişi bayoet namlu boyu ve çapı
BAYONET_SPAN = 11.1                # iki bayonet pimi uçtan uca çap
FLANGE_D, FLANGE_T = 12.7, 1.2     # ön beyaz naylon yalıtım flanşı
THREAD_L, THREAD_D = 9.9, 9.5      # 3/8-24 UNF beyaz naylon dişli gövde
FLAT_W = 8.69                      # dişli gövde D-düzlüğü
NUT_AF, NUT_T = 12.7, 4.7          # altıgen somun anahtar ağzı ve kalınlığı
CUP_D, CUP_ID = 2.1, 1.42          # merkez lehim çanağı dış/iç çapı
TAB_OFFSET = 3.0                   # ekran lehim tırnağının eksenden uzaklığı
CUT_D, CUT_FLAT = 9.7, 8.9         # önerilen panel D-delik kesiti


def _hex_points(cx, cy, af):
    """Anahtar ağzı `af` (px) olan yatay üst/alt kenarlı altıgen köşeleri."""
    r = af / math.sqrt(3)
    return [(round(cx + r*math.cos(math.radians(a)), 1),
             round(cy + r*math.sin(math.radians(a)), 1))
            for a in (0, 60, 120, 180, 240, 300)]


def _d_circle(d, cx, cy, dia, flat_h, fill='#ffffff', flat_top=True):
    """D-kesitli daire (panel kesiti veya dişli yalıtkan profili)."""
    r = dia / 2
    # flat_h: tam kenardan düz kenara toplam genişlik (dia - cut)
    dy_mag = flat_h - r   # merkezden düz kenara mesafe
    dy = -dy_mag if flat_top else dy_mag
    dx = math.sqrt(max(r*r - dy*dy, 0.1))
    if flat_top:
        a0 = math.atan2(dy, dx)
        a1 = math.atan2(dy, -dx)
        if a1 < a0:
            a1 += 2*math.pi
    else:
        a0 = math.atan2(dy, -dx)
        a1 = math.atan2(dy, dx)
        if a1 < a0:
            a1 += 2*math.pi
    pts = [(round(cx + r*math.cos(a0 + (a1 - a0)*i/28), 1),
            round(cy + r*math.sin(a0 + (a1 - a0)*i/28), 1)) for i in range(29)]
    d.path(pts, fill, True)


def on(d):
    """Ön görünüş: panel dışı BNC dişi eşleşme yüzü + sağda birebir ölçekli panel kesiti."""
    cx, cy = 96, 118

    # Arkada kalan altıgen somun (kesikli)
    d.path(_hex_points(cx, cy, NUT_AF*PX), 'none', True)
    d.root[-1].set('style', d.root[-1].get('style') + 'dashed=1;dashPattern=3 2;')

    # Ön beyaz naylon yalıtım flanşı (Ø12,7 mm)
    d.circle(cx, cy, FLANGE_D*PX, '#ffffff')

    # İki yatay bayonet kilitleme pimi (toplam 11,1 mm)
    bw = BAYONET_SPAN*PX
    d.rect(cx - bw/2, cy - 1.0*PX, bw, 2.0*PX, METAL)

    # Metal dış BNC dişi namlu (Ø9,6 mm) ve iç yalıtkan (Ø8,0 mm)
    d.circle(cx, cy, BARREL_D*PX, METAL)
    d.circle(cx, cy, 8.0*PX, '#ffffff')
    d.circle(cx, cy, 5.0*PX, LIGHT)
    # Merkez dişi kontak soketi (Ø2,1 mm)
    d.circle(cx, cy, 2.2*PX, METAL)
    d.circle(cx, cy, 1.0*PX, '#ffffff')

    # Arkada kalan ekran lehim tırnağı (kesikli dikdörtgen, saat 12 yönünde)
    ty = cy - TAB_OFFSET*PX
    drect(d, cx - 8, ty - 2, 16, 4)

    # Portlar: EKRAN yukarı (kesikli), ORTA aşağı (kesikli) — gövde dışına
    lead(d, 'EKRAN', (cx, ty - 2), (cx, 30), 'north', dashed=True)
    d.label(cx - 28, 8, 56, 14, 'EKRAN', 10, bold=True)
    lead(d, 'ORTA', (cx, cy + 1.1*PX), (cx, 206), 'south', dashed=True)
    d.label(cx - 28, 214, 56, 14, 'ORTA', 10, bold=True)

    # Sağda aynı ölçekte önerilen panel kesiti (D-delik: Ø9,7 × 8,9 mm)
    kx, ky = 240, 118
    d.rect(kx - 48, ky - 56, 96, 112, LIGHT, extra='rounded=1;arcSize=6;')
    _d_circle(d, kx, ky, CUT_D*PX, CUT_FLAT*PX, '#ffffff', flat_top=True)
    # Eksen çizgileri
    line(d, (kx - 38, ky), (kx + 38, ky))
    d.root[-1].set('style', d.root[-1].get('style') + 'dashed=1;dashPattern=4 3;')
    line(d, (kx, ky - 38), (kx, ky + 38))
    d.root[-1].set('style', d.root[-1].get('style') + 'dashed=1;dashPattern=4 3;')
    d.label(kx - 52, 42, 104, 14, 'Panel kesiti', 10, bold=True)
    d.label(kx - 54, 178, 108, 14, 'Ø9,7 × 8,9 mm D-delik', 9, color=GRAY)
    d.label(kx - 54, 192, 108, 14, 'maks. panel 4,7 mm', 8, color=GRAY)

    d.label(10, 234, 296, 14, 'Önden (panel dışından) bakış · kesikli: arkadaki lehim uçları', 9, color=GRAY)


def arka(d):
    """Arka görünüş: panel içi lehim uçları (merkez lehim çanağı ORTA + üstte yassı EKRAN tırnağı)."""
    cy = 118

    # Metal altıgen somun (12,7 mm anahtar ağzı)
    d.path(_hex_points(CX, cy, NUT_AF*PX), METAL, True)
    # Somun iç pah çemberi
    d.circle(CX, cy, (NUT_AF - 0.6)*PX, LIGHT)

    # Beyaz naylon arka yalıtkan gövde (D-düzlüğü üstte)
    _d_circle(d, CX, cy, THREAD_D*PX, FLAT_W*PX, '#ffffff', flat_top=True)
    # İç yalıtkan bilezik
    d.circle(CX, cy, 6.2*PX, '#ffffff')

    # Üstte (saat 12 yönünde) EKRAN yassı metal lehim tırnağı
    ty = cy - TAB_OFFSET*PX
    d.rect(CX - 9, ty - 2.5, 18, 5, METAL)
    lead(d, 'EKRAN', (CX, ty - 2.5), (CX, 30), 'north')
    d.label(CX - 28, 8, 56, 14, 'EKRAN', 10, bold=True)

    # Merkezde ORTA altın/metal lehim çanağı (Ø2,1 mm dış, Ø1,42 mm iç)
    d.circle(CX, cy, CUP_D*PX, METAL)
    d.circle(CX, cy, CUP_ID*PX, '#ffffff')
    lead(d, 'ORTA', (CX, cy + (CUP_D/2)*PX), (CX, 206), 'south')
    d.label(CX - 28, 214, 56, 14, 'ORTA', 10, bold=True)

    # Arka görünüş bilgi notları
    d.label(8, 234, 300, 14, 'Arkadan (lehim tarafından) bakış · gövde panelden izoledir', 9, color=GRAY)


def yan(d):
    """Yan görünüş: solda BNC dişi namlu (panel dışı), sağda yalıtkan dişli gövde, somun ve lehim uçları."""
    x0 = 24     # ön BNC yüzü
    cy = 96     # eksen y

    # X konumları (mm → px, soldan sağa toplam 30,0 mm)
    x_flange = x0 + BARREL_L*PX                  # 98.1  (ön flanş başlangıcı)
    x_thread = x_flange + FLANGE_T*PX            # 105.9 (naylon dişli gövde başlangıcı)
    x_rear = x_thread + THREAD_L*PX              # 170.25 (naylon dişli gövde sonu)
    x_end = x0 + TOTAL_L*PX                      # 219.0 (arka uç sonu)

    # 1) Ön BNC dişi metal namlu (11,4 × Ø9,6 mm)
    bh = BARREL_D*PX
    d.rect(x0, cy - bh/2, BARREL_L*PX, bh, LIGHT)
    # Bayonet namlu kademe çizgileri (standart BNC profili)
    for dx_mm in (2.8, 5.2, 8.6):
        lx = x0 + dx_mm*PX
        line(d, (lx, cy - bh/2), (lx, cy + bh/2))
    # Üst ve alt bayonet kilitleme pimleri (toplam 11,1 mm)
    lug_x = x0 + 4.8*PX
    lug_h = ((BAYONET_SPAN - BARREL_D)/2)*PX
    d.rect(lug_x - 1.0*PX, cy - bh/2 - lug_h, 2.0*PX, lug_h, METAL)
    d.rect(lug_x - 1.0*PX, cy + bh/2, 2.0*PX, lug_h, METAL)

    # 2) Ön beyaz naylon yalıtım flanşı (1,2 × Ø12,7 mm)
    fh = FLANGE_D*PX
    d.rect(x_flange, cy - fh/2, FLANGE_T*PX, fh, '#ffffff')

    # 3) Panel düzlemi (flanşın hemen arkası)
    line(d, (x_thread + 1, cy - fh/2 - 26), (x_thread + 1, cy + fh/2 + 18))
    d.root[-1].set('style', d.root[-1].get('style') + 'dashed=1;dashPattern=3 2;')
    d.label(x_thread - 30, cy - fh/2 - 42, 62, 14, 'panel yüzü', 8, color=GRAY)

    # 4) Beyaz naylon 3/8-24 UNF dişli gövde (9,9 × Ø9,5 mm, üstte D-düzlüğü 8,69 mm)
    th_bot = (THREAD_D/2)*PX
    th_top = (FLAT_W - THREAD_D/2)*PX
    d.rect(x_thread, cy - th_top, THREAD_L*PX, th_top + th_bot, '#ffffff')
    # Diş çizgileri (panel arkası boşluk + somun altı)
    for k in range(1, 10):
        tx = x_thread + k*1.0*PX
        if tx < x_rear - 2:
            line(d, (tx, cy - th_top + 1), (tx, cy + th_bot - 1))

    # 5) Metal tırtıllı rondela + altıgen somun (panel kalınlığı ~2,5 mm sonrası örnek konum)
    x_wash = x_thread + 2.5*PX
    d.rect(x_wash, cy - fh/2, 1.1*PX, fh, METAL)
    x_nut = x_wash + 1.1*PX
    nut_w = NUT_T*PX
    nut_h = (NUT_AF / math.sqrt(3) * 2) * PX   # köşeden köşeye yükseklik (~14,7 mm)
    d.rect(x_nut, cy - nut_h/2, nut_w, nut_h, METAL, extra='rounded=1;arcSize=8;')
    # Altıgen somunun 3 yüzey ayrım çizgileri
    for s in (-1, 1):
        line(d, (x_nut, cy + s*nut_h*0.25), (x_nut + nut_w, cy + s*nut_h*0.25))

    # 6) Somun arkasındaki beyaz naylon omuz yakası (fotoğraftaki arka yalıtkan çıkıntı)
    d.rect(x_rear, cy - 3.6*PX, 1.8*PX, 7.2*PX, '#ffffff')

    # 7) Arka lehim uçları:
    #    - Üstte yassı metal EKRAN tırnağı (lehim delikli)
    ty = cy - TAB_OFFSET*PX
    tab_x0 = x_rear + 1.8*PX
    d.rect(tab_x0, ty - 2.2, x_end - tab_x0, 4.4, METAL)
    d.circle(x_end - 8, ty, 3, '#ffffff')

    #    - Merkezde ORTA lehim çanağı (Ø2,1 mm, U-oyuklu)
    cup_h = CUP_D*PX
    cup_end = x_end - 2.5
    d.rect(tab_x0, cy - cup_h/2, cup_end - tab_x0, cup_h, METAL)
    # Lehim çanağı U-kesiti
    d.path([(cup_end, cy - cup_h*0.32), (cup_end - 11, cy - cup_h*0.32),
            (cup_end - 14, cy), (cup_end - 11, cy + cup_h*0.32),
            (cup_end, cy + cup_h*0.32)], '#ffffff', True)

    # Portlar sağa (east) gövde dışına: 38 px aralıklı; etiketler kablo çıkış yönünün (doğu) önünü kapatmaz
    px_port = 266
    py_ekran = cy - 22
    py_orta = cy + 16
    d.label(x_end + 2, py_ekran - 19, 44, 14, 'EKRAN', 10, 'center', True)
    d.label(x_end + 2, py_orta + 6, 44, 14, 'ORTA', 10, 'center', True)
    lead(d, 'EKRAN', (x_end, ty), (px_port, py_ekran), 'east')
    lead(d, 'ORTA', (cup_end, cy), (px_port, py_orta), 'east')

    # Alt notlar
    d.label(14, 158, 120, 14, '◂ BNC dişi (panel dışı)', 8, 'left', color=GRAY)
    d.label(150, 158, 156, 14, 'izoleli lehim uçları ▸', 8, 'right', color=GRAY)
    d.label(14, 174, 288, 14, 'Toplam boy 30,0 mm · beyaz naylon flanş/diş panelden yalıtır', 9, color=GRAY)


def sembol(d):
    """Bağlantı sembolü: izoleli dişi koaksiyel BNC konnektör (ORTA + EKRAN)."""
    d.rect(56, 16, 198, 150, LIGHT)
    d.label(58, 22, 194, 18, 'BNC121', 12, bold=True)
    d.label(58, 40, 194, 14, 'BNC dişi şase · 50 Ω · izoleli', 9, color=GRAY)

    # Koaksiyel dişi soket sembolü (sol tarafta)
    yc = 92
    ye = 128
    # Dış ekran kılıfı (yarım çember/açık dikdörtgen)
    d.path([(96, yc - 18), (126, yc - 18), (126, yc + 18), (96, yc + 18)], '#ffffff', False)
    # İç dişi soket çatalı
    d.path([(104, yc - 6), (112, yc), (104, yc + 6)])
    line(d, (112, yc), (254, yc))

    # Ekran hattı (alt koldan sağdaki EKRAN ucuna)
    dot(d, 114, yc + 18, 3)
    line(d, (114, yc + 18), (114, ye))
    line(d, (114, ye), (254, ye))

    # Sağ sembol uçları (east)
    stub(d, 254, yc, 'ORTA', True)
    d.label(166, yc - 16, 84, 14, 'ORTA (sinyal)', 10, 'right', True)
    stub(d, 254, ye, 'EKRAN', True)
    d.label(166, ye - 16, 84, 14, 'EKRAN (dış)', 10, 'right', True)

    d.label(58, 146, 194, 14, 'Dış ekran panelden elektriksel olarak izoledir', 9, color=GRAY)


PARCA = dict(
    brand='Karaköy Elektronik',
    part='BNC121',
    desc='BNC dişi izoleli şase (panel) konnektörü · 50 Ω · lehim çanağı ve yalıtımlı ekran tırnağı',
    source='https://s3.us-west-2.amazonaws.com/catsy.582/C031-10-RFX.pdf',
    source_label='Referans teknik çizim (Amphenol 31-10-RFX) · ürün: karakoyelektronik.com/urun/bnc121',
    note=('Karaköy Elektronik sayfasında teknik çizim yoktur; boyutlar (30 mm boy, Ø12,7 mm flanş/somun) ve panel kesiti (Ø9,7 × 8,9 mm D-delik) '
          'ürün fotoğrafıyla özdeş Amphenol 31-10-RFX çiziminden alındı — montaj öncesi kumpasla doğrula. EKRAN ucu panelden izoledir.'),
    pins=('ORTA', 'EKRAN'),
    views=[
        ('Ön görünüş', 252, on),
        ('Arka görünüş', 252, arka),
        ('Yan görünüş', 194, yan),
        ('Bağlantı sembolü', 182, sembol),
    ],
)
