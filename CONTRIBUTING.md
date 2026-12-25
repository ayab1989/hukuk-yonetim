# Katkı Rehberi

`hukuk-yonetim` projesine katkı sağlamak istediğiniz için teşekkürler.

## Geliştirme Ortamı

Harici bağımlılık yoktur; Python 3.10+ yeterlidir:

```bash
git clone https://github.com/ayab1989/hukuk-yonetim.git
cd hukuk-yonetim
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Katkı Alanları

- **Yeni yıllar için dini bayram takvimleri** (`src/hukuk_yonetim/takvim.py`)
- **Özel usul süreleri ve istisnalar** (ör. HMK m. 103 adli tatilde görülen işler, iş/tüketici/idari yargı özel kuralları)
- **UYAP / UDF ve belge yardımcıları** (planlanan modüller)
- **Test senaryoları ve içtihat referansları**

## Pull Request Kuralları

1. Her yeni davranış veya hata düzeltmesi için `tests/` altında birim test ekleyin.
2. Hesaplama kuralı değişikliğinde ilgili kanun maddesini veya içtihadı PR açıklamasında belirtin.
3. PR göndermeden önce tüm testlerin geçtiğinden emin olun.
