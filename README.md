# hukuk-yonetim

[![CI](https://github.com/ayab1989/hukuk-yonetim/actions/workflows/ci.yml/badge.svg)](https://github.com/ayab1989/hukuk-yonetim/actions/workflows/ci.yml)

Türk usul hukuku için sıfır bağımlılıklı, açık kaynak **süre, e-tebligat (UETS), resmî tatil ve adli tatil hesaplama** Python kütüphanesi ve komut satırı aracı.

## Özellikler

- **Usul Kanunları**: HMK, İYUK, CMK ve İİK için temel süre hesaplama kuralları.
- **UETS E-Tebligat**: Tebligat Kanunu m. 7/a uyarınca elektronik tebligatın ulaştığı tarihten itibaren 5. günün sonunda tebliğ sayılması.
- **Adli Tatil / Çalışmaya Ara Verme (20 Temmuz – 31 Ağustos)**:
  - **HMK m. 104**: Son günü adli tatile rastlayan süreler 7 gün uzar (7 Eylül).
  - **İYUK m. 8/3 & m. 61**: Son günü çalışmaya ara vermeye rastlayan süreler 7 gün uzar (7 Eylül).
  - **CMK m. 331/4**: Son günü adli tatile rastlayan süreler 3 gün uzar (3 Eylül).
  - **İİK m. 19**: İcra işlerinde adli tatil uygulanmaz (isteğe bağlı olarak HMK m. 103 kapsamındaki işler için de kapatılabilir).
- **Resmî Tatil & Arife Takvimi**: 2429 sayılı Kanun sabit tatilleri, 2025–2027 dini bayram ve arife tarihleri, Yargıtay içtihadına uygun yarım gün (arife) uzaması ve özel `ek_tatiller` desteği.
- **Ay ve Artık Yıl Kuralları**: HMK m. 92/2 uyarınca ay sonu ve 29 Şubat karşılık gün hesabı.
- **Gerekçeli Çıktı**: Her hesaplama, tarihin neden uzadığını adım adım açıklayan bir döküm üretir.

## Kurulum

Harici bağımlılık yoktur (Python 3.10+):

```bash
git clone https://github.com/ayab1989/hukuk-yonetim.git
cd hukuk-yonetim
pip install -e .
```

Kurulum yapmadan doğrudan kaynak koddan da çalıştırabilirsiniz:

```bash
PYTHONPATH=src python3 -m hukuk_yonetim --help
```

## Python Kullanımı

```python
from datetime import date
from hukuk_yonetim import SureBirimi, UsulKanunu, sure_hesapla

sonuc = sure_hesapla(
    date(2026, 7, 15),
    14,
    SureBirimi.GUN,
    kanun=UsulKanunu.HMK,
    e_tebligat=True,
)

print(sonuc.kesin_son_gun)  # 2026-09-07
for adim in sonuc.adimlar:
    print("-", adim)
```

## Komut Satırı (CLI) Kullanımı

```bash
# 15.07.2026 tebliğ tarihli, 14 günlük HMK süresi
hukuk-sure hesapla --tarih 15.07.2026 --sure 14 --birim gun --kanun hmk

# UETS'ye 01.12.2026'da ulaşan e-tebligat için 2 haftalık süre (JSON çıktı)
hukuk-sure hesapla --tarih 2026-12-01 --sure 2 --birim hafta --kanun hmk --e-tebligat --json

# 2026 Türkiye resmî tatillerini listele
hukuk-sure tatiller --yil 2026
```

## Mevzuat Özeti

| Kanun | Adli Tatil Dönemi | Uzama Kuralı | Varsayılan |
| --- | --- | --- | --- |
| HMK (m. 92, 93, 102–104) | 20 Temmuz – 31 Ağustos | +7 gün (7 Eylül) | Uygulanır |
| İYUK (m. 8, 61) | 20 Temmuz – 31 Ağustos | +7 gün (7 Eylül) | Uygulanır |
| CMK (m. 39, 331) | 20 Temmuz – 31 Ağustos | +3 gün (3 Eylül) | Uygulanır |
| İİK (m. 19) | Uygulanmaz | — | Uygulanmaz |

## Testler

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Sorumluluk Reddi

Bu kütüphane geliştiriciler ve hukukçular için yardımcı bir açık kaynak araçtır; hukuki danışmanlık niteliği taşımaz. Adli tatilde görülen ivedi işler (HMK m. 103), özel kanun süreleri, idari tatil kararları ve somut dosya koşulları her zaman ilgili mevzuat çerçevesinde ayrıca kontrol edilmelidir.

## Lisans

[MIT](LICENSE)
