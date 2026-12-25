"""Türkiye resmî tatil takvimi, adli tatil ve iş günü yardımcıları."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Iterable


@dataclass(frozen=True)
class TatilGunu:
    """Resmî tatil veya arife (yarım gün) kaydı."""

    tarih: date
    ad: str
    yarim_gun: bool = False


# 2429 sayılı Ulusal Bayram ve Genel Tatiller Hakkında Kanun uyarınca sabit tatiller
_SABIT_TATILLER: tuple[tuple[int, int, str, bool], ...] = (
    (1, 1, "Yılbaşı", False),
    (4, 23, "Ulusal Egemenlik ve Çocuk Bayramı", False),
    (5, 1, "Emek ve Dayanışma Günü", False),
    (5, 19, "Atatürk'ü Anma, Gençlik ve Spor Bayramı", False),
    (7, 15, "Demokrasi ve Millî Birlik Günü", False),
    (8, 30, "Zafer Bayramı", False),
    (10, 28, "Cumhuriyet Bayramı Arifesi (Yarım Gün)", True),
    (10, 29, "Cumhuriyet Bayramı", False),
)

# 2025-2027 yılları arası dini bayram ve arife tarihleri
_DINI_BAYRAMLAR: dict[int, tuple[tuple[int, int, str, bool], ...]] = {
    2025: (
        (3, 29, "Ramazan Bayramı Arifesi (Yarım Gün)", True),
        (3, 30, "Ramazan Bayramı 1. Gün", False),
        (3, 31, "Ramazan Bayramı 2. Gün", False),
        (4, 1, "Ramazan Bayramı 3. Gün", False),
        (6, 5, "Kurban Bayramı Arifesi (Yarım Gün)", True),
        (6, 6, "Kurban Bayramı 1. Gün", False),
        (6, 7, "Kurban Bayramı 2. Gün", False),
        (6, 8, "Kurban Bayramı 3. Gün", False),
        (6, 9, "Kurban Bayramı 4. Gün", False),
    ),
    2026: (
        (3, 19, "Ramazan Bayramı Arifesi (Yarım Gün)", True),
        (3, 20, "Ramazan Bayramı 1. Gün", False),
        (3, 21, "Ramazan Bayramı 2. Gün", False),
        (3, 22, "Ramazan Bayramı 3. Gün", False),
        (5, 26, "Kurban Bayramı Arifesi (Yarım Gün)", True),
        (5, 27, "Kurban Bayramı 1. Gün", False),
        (5, 28, "Kurban Bayramı 2. Gün", False),
        (5, 29, "Kurban Bayramı 3. Gün", False),
        (5, 30, "Kurban Bayramı 4. Gün", False),
    ),
    2027: (
        (3, 8, "Ramazan Bayramı Arifesi (Yarım Gün)", True),
        (3, 9, "Ramazan Bayramı 1. Gün", False),
        (3, 10, "Ramazan Bayramı 2. Gün", False),
        (3, 11, "Ramazan Bayramı 3. Gün", False),
        (5, 15, "Kurban Bayramı Arifesi (Yarım Gün)", True),
        (5, 16, "Kurban Bayramı 1. Gün", False),
        (5, 17, "Kurban Bayramı 2. Gün", False),
        (5, 18, "Kurban Bayramı 3. Gün", False),
        (5, 19, "Kurban Bayramı 4. Gün", False),
    ),
}

DESTEKLENEN_DINI_BAYRAM_YILLARI: frozenset[int] = frozenset(_DINI_BAYRAMLAR.keys())


def yilin_tatilleri(
    yil: int,
    *,
    yarim_gunleri_dahil_et: bool = True,
    ek_tatiller: Iterable[date | TatilGunu] | None = None,
) -> list[TatilGunu]:
    """Verilen yılın resmî tatillerini tarih sırasıyla döndürür."""
    kayitlar: dict[date, TatilGunu] = {}

    for ay, gun, ad, yarim in _SABIT_TATILLER:
        if yarim and not yarim_gunleri_dahil_et:
            continue
        tarih = date(yil, ay, gun)
        kayitlar[tarih] = TatilGunu(tarih=tarih, ad=ad, yarim_gun=yarim)

    for ay, gun, ad, yarim in _DINI_BAYRAMLAR.get(yil, ()):
        if yarim and not yarim_gunleri_dahil_et:
            continue
        tarih = date(yil, ay, gun)
        if tarih in kayitlar:
            mevcut = kayitlar[tarih]
            kayitlar[tarih] = TatilGunu(
                tarih=tarih,
                ad=f"{mevcut.ad} / {ad}",
                yarim_gun=mevcut.yarim_gun and yarim,
            )
        else:
            kayitlar[tarih] = TatilGunu(tarih=tarih, ad=ad, yarim_gun=yarim)

    if ek_tatiller:
        for oge in ek_tatiller:
            if isinstance(oge, TatilGunu):
                if oge.tarih.year == yil and (yarim_gunleri_dahil_et or not oge.yarim_gun):
                    kayitlar[oge.tarih] = oge
            elif oge.year == yil:
                kayitlar[oge] = TatilGunu(tarih=oge, ad="Ek Tatil", yarim_gun=False)

    return sorted(kayitlar.values(), key=lambda t: t.tarih)


def resmi_tatil_bilgisi(
    tarih: date,
    *,
    yarim_gunleri_tatil_say: bool = True,
    ek_tatiller: Iterable[date | TatilGunu] | None = None,
) -> TatilGunu | None:
    """Tarih resmî tatilse ilgili TatilGunu kaydını, değilse None döndürür."""
    tatiller = yilin_tatilleri(
        tarih.year,
        yarim_gunleri_dahil_et=yarim_gunleri_tatil_say,
        ek_tatiller=ek_tatiller,
    )
    for tatil in tatiller:
        if tatil.tarih == tarih:
            return tatil
    return None


def resmi_tatil_mi(
    tarih: date,
    *,
    yarim_gunleri_tatil_say: bool = True,
    ek_tatiller: Iterable[date | TatilGunu] | None = None,
) -> bool:
    """Tarihin Türkiye resmî tatiline denk gelip gelmediğini döndürür."""
    return (
        resmi_tatil_bilgisi(
            tarih,
            yarim_gunleri_tatil_say=yarim_gunleri_tatil_say,
            ek_tatiller=ek_tatiller,
        )
        is not None
    )


def hafta_sonu_mu(tarih: date) -> bool:
    """Tarihin Cumartesi (5) veya Pazar (6) olup olmadığını döndürür."""
    return tarih.weekday() >= 5


def is_gunu_mu(
    tarih: date,
    *,
    yarim_gunleri_tatil_say: bool = True,
    ek_tatiller: Iterable[date | TatilGunu] | None = None,
) -> bool:
    """Tarihin hafta içi ve tam çalışma günü (iş günü) olup olmadığını döndürür."""
    if hafta_sonu_mu(tarih):
        return False
    return not resmi_tatil_mi(
        tarih,
        yarim_gunleri_tatil_say=yarim_gunleri_tatil_say,
        ek_tatiller=ek_tatiller,
    )


def sonraki_is_gunu(
    tarih: date,
    *,
    yarim_gunleri_tatil_say: bool = True,
    ek_tatiller: Iterable[date | TatilGunu] | None = None,
) -> date:
    """Verilen tarih iş günü değilse takip eden ilk iş gününü döndürür."""
    aday = tarih
    while not is_gunu_mu(
        aday,
        yarim_gunleri_tatil_say=yarim_gunleri_tatil_say,
        ek_tatiller=ek_tatiller,
    ):
        aday += timedelta(days=1)
    return aday


def adli_tatil_mi(tarih: date) -> bool:
    """Tarihin 20 Temmuz - 31 Ağustos arasındaki adli tatil dönemine denk gelip gelmediğini döndürür.

    Dayanak: HMK m. 102, İYUK m. 61 (çalışmaya ara verme), CMK m. 331.
    """
    baslangic = date(tarih.year, 7, 20)
    bitis = date(tarih.year, 8, 31)
    return baslangic <= tarih <= bitis
