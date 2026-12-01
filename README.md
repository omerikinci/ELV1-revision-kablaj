# ELV1 Revision · Kablaj

[ELV1-revision](https://github.com/omerikinci/ELV1-revision) donanımı için draw.io kablaj çizimleri, konnektör kütüphanesi ve parça görünüşleri.

## Dosyalar

| Dosya | İçerik |
| --- | --- |
| `ELV1-revision-konnektor-kutuphanesi.xml` | draw.io şekil kütüphanesi: 91 şekil, her terminal ayrı bağlantı noktası |
| `ELV1-revision-konnektorler.drawio` | Bütün parçaların görünüş kataloğu (18 sayfa, kaynaklar dahil) |
| `ELV1 revisionVoltage Selecter.drawio` | Voltaj seçici blok şeması |
| `onizleme/` | Sayfaların PNG önizlemeleri |
| `araclar/` | Kütüphaneyi ve kataloğu üreten Python betikleri, terminal kontrolü ve draw.io sürükleme testi |

## Kütüphaneyi draw.io'da açmak

1. draw.io'da **Dosya → Kütüphane aç** (File → Open Library) menüsünü seç.
2. `ELV1-revision-konnektor-kutuphanesi.xml` dosyasını aç.
3. Şekli sayfaya sürükle. Kabloyu terminal ucundaki küçük daireden çek.

## Parçalar

**Konnektörler** — DEGSON 2EDGK / 2EDGVC-5.08-02P, CONNFLY I-DS1066-SCW003 / DS1066-3MVW6X, AMASS XT60-F / XT60-M, KLS L-KLS1-XL4-2.00-2X10-H / -S

**Güç** — Jinghan AF123-6 (ON–OFF–ON rocker anahtar), MEAN WELL LRS-50-24 (24 V 2,2 A güç kaynağı), Motorobit KOM.KNN.03.000046 (IEC C14 sigortalı güç girişi)

| | |
| --- | --- |
| ![AF123-6](onizleme/06-AF123-6.png) | ![LRS-50-24](onizleme/07-LRS-50-24.png) |
| ![Güç girişi](onizleme/08-KOM.KNN.03.000046.png) | ![Voltaj seçici](onizleme/voltage-selecter.png) |

**Panel ve kart parçaları**

| Parça | Ne | Önizleme |
| --- | --- | --- |
| Xiamen Precise PCM2004D-FL-YBW-01 + I2C | 20×4 karakter LCD, arkasında PCF8574 I2C modülü · 4 pin: GND, VCC (+5 V), SDA, SCL | [sayfa](onizleme/09-PCM2004D-I2C.png) |
| Karaköy AF40 | 16 mm metal yaylı buton, 1NO, vida terminal | [sayfa](onizleme/10-AF40.png) |
| KLS L-KLS4-EC1101S-5A-L15-5 | Basmalı döner enkoder (A/C/B + D/E) | [sayfa](onizleme/11-L-KLS4-EC1101S-5A-L15-5.png) |
| Karaköy BNC121 | İzoleli panel tipi dişi BNC | [sayfa](onizleme/12-BNC121.png) |
| Robiz RBZ.100.157 | Çift 4 mm banana soket terminali | [sayfa](onizleme/13-banana-RBZ.100.157.png) |
| AMASS XT60E-M | Panel tipi erkek XT60 | [sayfa](onizleme/14-XT60E-M.png) |
| Jinghan AF122 | ON–OFF 2 kutuplu rocker anahtar (KCD1) | [sayfa](onizleme/15-AF122.png) |
| KLS L-KLS1-181B-W | Dikey USB Tip-A dişi | [sayfa](onizleme/16-L-KLS1-181B-W.png) |
| KLS L-KLS1-151-W | Yatay USB Tip-B dişi | [sayfa](onizleme/17-L-KLS1-151-W.png) |
| 1×3 pin header (KSTK-907) | 2,54 mm düz erkek header | [sayfa](onizleme/18-pin-header-1x3.png) |

Her sayfanın altındaki not, ölçülerin ve pin sırasının hangi kaynaktan alındığını ve neyin doğrulanması gerektiğini yazar.

Diğer konnektör sayfaları: [üst](onizleme/01-ust-gorunus.png) · [ön](onizleme/02-on-gorunus.png) · [yan](onizleme/03-yan-gorunus.png) · [semboller](onizleme/04-baglanti-sembolu.png) · [kaynaklar](onizleme/05-kaynaklar.png)

## Montaj öncesi doğrulanacaklar

- **AF123-6:** Ortak uçlar (A2, B2) ve I/II konumlarının hangi uca bağladığı tipik DPDT yapısına göre çizildi. Süreklilik ölçümüyle doğrula.
- **LRS-50-24:** Terminal sırası üretici çiziminden alındı. V.ADJ ve LED konumu temsilidir.
- **Güç girişi:** Arka görünüş ürün fotoğrafına göre çizildi. F (sigortalı L) yolunu ölçerek doğrula.
- **LCD + I2C modülü:** Modül 41,5×19 mm kabul edildi; modül üzerindeki entegre, trimpot ve jumper konumları temsilidir. 4 pinli çıkışın sırasını modülün üzerindeki yazıdan doğrula.
- **AF40:** Üretici çizimi yok; ölçüler eşdeğer ONPOW GQ16H-10'dan. Panel delmeden önce ölç.
- **BNC121:** Üretici çizimi yok; ölçüler ve D-delik eşdeğer Amphenol 31-10-RFX'ten. Panel delmeden önce ölç.
- **Enkoder:** KLS çizimi 20 mm milli varyantı gösterir; burç boyunu parçadan doğrula. A ile B yer değiştirirse dönüş yönü ters çıkar.
- **Banana soket:** Gövde simetrik; kırmızı/siyah tarafı montaja göre değişebilir.
- **XT60E-M:** Eski V1.2 sürümünde vida aralığı 20,0 mm olabilir (çizim 20,5 mm).
- **DEGSON:** A/B eşleşme konum kodlarıdır. Kartın 1/2 numaralarıyla montaj öncesi eşleştir.

## Yeni parça eklemek

Üretim sırası: `araclar/eski_konnektorler.py` (ilk 4 konnektör, sayfa 1–5) → `araclar/guc_parcalari.py .` (güç parçaları; 45. girdiden sonrasını siler, bu yüzden ardından mutlaka derle çalıştırılır) → `araclar/derle.py .` (diğer parçalar). Statik kontrol: `python3 araclar/kontrol.py ELV1-revision-konnektor-kutuphanesi.xml`.

1. `araclar/parcalar/<ad>.py` içinde `PARCA` tanımla (biçim: `araclar/derle.py` açıklaması, şablon: `araclar/parcalar/_ornek.py`).
2. `araclar/derle.py` içindeki `SIRA` listesine adı ekle.
3. `python3 araclar/derle.py /tmp/cikti --sadece <ad>` ile dene, sonra `python3 araclar/derle.py .` ile repo dosyalarını üret.
4. `araclar/qa.py` ile draw.io içinde her terminale kablo sürükleme testini çalıştır.

## Skill

Bu repodaki araçların genel hâli ayrı bir ajan skill'i olarak duruyor: [drawio-kablaj-skill](https://github.com/omerikinci/drawio-kablaj-skill). Repodaki `kablaj.json` sayesinde skill'in derleyicisi bu kütüphaneyi bayt bayt aynı üretir:
`python3 <skill>/scripts/derle.py .`
