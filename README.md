# ELV1 Revision · Kablaj

[ELV1-revision](https://github.com/omerikinci/ELV1-revision) donanımı için draw.io kablaj çizimleri, konnektör kütüphanesi ve parça görünüşleri.

## Dosyalar

| Dosya | İçerik |
| --- | --- |
| `ELV1-revision-konnektor-kutuphanesi.xml` | draw.io şekil kütüphanesi: 45 şekil, her terminal ayrı bağlantı noktası |
| `ELV1-revision-konnektorler.drawio` | Bütün parçaların görünüş kataloğu (8 sayfa + kaynaklar) |
| `ELV1 revisionVoltage Selecter.drawio` | Voltaj seçici blok şeması |
| `onizleme/` | Sayfaların PNG önizlemeleri |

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

Diğer konnektör sayfaları: [üst](onizleme/01-ust-gorunus.png) · [ön](onizleme/02-on-gorunus.png) · [yan](onizleme/03-yan-gorunus.png) · [semboller](onizleme/04-baglanti-sembolu.png) · [kaynaklar](onizleme/05-kaynaklar.png)

## Montaj öncesi doğrulanacaklar

- **AF123-6:** Ortak uçlar (A2, B2) ve I/II konumlarının hangi uca bağladığı tipik DPDT yapısına göre çizildi. Süreklilik ölçümüyle doğrula.
- **LRS-50-24:** Terminal sırası üretici çiziminden alındı. V.ADJ ve LED konumu temsilidir.
- **Güç girişi:** Arka görünüş ürün fotoğrafına göre çizildi. F (sigortalı L) yolunu ölçerek doğrula.
- **DEGSON:** A/B eşleşme konum kodlarıdır. Kartın 1/2 numaralarıyla montaj öncesi eşleştir.
