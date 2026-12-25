"""Türk usul hukuku (HMK, İYUK, CMK, İİK) süre ve e-tebligat hesaplama motoru."""

from __future__ import annotations

import calendar
from dataclasses import dataclass, field
from datetime import date, timedelta
from enum import Enum
from typing import Iterable

from hukuk_yonetim.takvim import (
    TatilGunu,
    adli_tatil_mi,
    hafta_sonu_mu,
    is_gunu_mu,
    resmi_tatil_bilgisi,
    sonraki_is_gunu,
)


class UsulKanunu(str, Enum):
    """Desteklenen usul kanunları."""

    HMK = "hmk"
    IYUK = "iyuk"
    CMK = "cmk"
    IIK = "iik"


class SureBirimi(str, Enum):
    """Süre birimi."""

    GUN = "gun"
    HAFTA = "hafta"
    AY = "ay"
    YIL = "yil"


@dataclass(frozen=True)
class SureSonucu:
    """Süre hesaplamasının ayrıntılı sonucu ve adım adım gerekçesi."""

    giris_tarihi: date
    teblig_tarihi: date
    e_tebligat: bool
    sure: int
    birim: SureBirimi
    kanun: UsulKanunu
    ham_son_gun: date
    kesin_son_gun: date
    adli_tatil_uzamasi: bool = False
    tatil_uzamasi: bool = False
    adimlar: list[str] = field(default_factory=list)


def e_tebligat_teblig_tarihi(ulasma_tarihi: date) -> date:
    """UETS elektronik tebligatın hukuken tebliğ edilmiş sayıldığı tarihi döndürür.

    Tebligat Kanunu m. 7/a ve Elektronik Tebligat Yönetmeliği m. 9/6 uyarınca
    elektronik tebligat, muhatabın elektronik adresine ulaştığı tarihi izleyen
    5. günün sonunda yapılmış sayılır.
    """
    return ulasma_tarihi + timedelta(days=5)


def _ay_ekle(tarih: date, ay_sayisi: int) -> date:
    """HMK m. 92/2 kuralına göre ay ekler; son ayda karşılık gün yoksa ayın son gününü döner."""
    toplam_ay = (tarih.month - 1) + ay_sayisi
    yeni_yil = tarih.year + toplam_ay // 12
    yeni_ay = (toplam_ay % 12) + 1
    son_gun = calendar.monthrange(yeni_yil, yeni_ay)[1]
    return date(yeni_yil, yeni_ay, min(tarih.day, son_gun))


def _yil_ekle(tarih: date, yil_sayisi: int) -> date:
    """HMK m. 92/2 kuralına göre yıl ekler; 29 Şubat için artık olmayan yılda 28 Şubat döner."""
    yeni_yil = tarih.year + yil_sayisi
    son_gun = calendar.monthrange(yeni_yil, tarih.month)[1]
    return date(yeni_yil, tarih.month, min(tarih.day, son_gun))


def _ham_son_gun_hesapla(teblig_tarihi: date, sure: int, birim: SureBirimi) -> date:
    if birim == SureBirimi.GUN:
        return teblig_tarihi + timedelta(days=sure)
    if birim == SureBirimi.HAFTA:
        return teblig_tarihi + timedelta(weeks=sure)
    if birim == SureBirimi.AY:
        return _ay_ekle(teblig_tarihi, sure)
    if birim == SureBirimi.YIL:
        return _yil_ekle(teblig_tarihi, sure)
    raise ValueError(f"Desteklenmeyen süre birimi: {birim}")


def _adli_tatil_uzatma_gunu(kanun: UsulKanunu) -> int | None:
    if kanun in (UsulKanunu.HMK, UsulKanunu.IYUK):
        return 7  # HMK m. 104 / İYUK m. 8/3 -> 7 Eylül
    if kanun == UsulKanunu.CMK:
        return 3  # CMK m. 331/4 -> 3 Eylül
    return None  # İİK m. 19 -> icra işlerinde adli tatil uygulanmaz


def sure_hesapla(
    tarih: date,
    sure: int,
    birim: SureBirimi | str = SureBirimi.GUN,
    *,
    kanun: UsulKanunu | str = UsulKanunu.HMK,
    e_tebligat: bool = False,
    adli_tatil_tabi: bool | None = None,
    yarim_gunleri_tatil_say: bool = True,
    ek_tatiller: Iterable[date | TatilGunu] | None = None,
) -> SureSonucu:
    """Türk usul hukuku kurallarına göre kesin son günü hesaplar.

    Parametreler:
        tarih: Tebliğ/tefhim tarihi (e_tebligat=True ise UETS'ye ulaşma tarihi).
        sure: Süre miktarı (sıfır veya pozitif tam sayı).
        birim: SureBirimi ('gun', 'hafta', 'ay', 'yil').
        kanun: UsulKanunu ('hmk', 'iyuk', 'cmk', 'iik').
        e_tebligat: True ise tarih UETS'ye ulaşma tarihi kabul edilip +5 gün uygulanır.
        adli_tatil_tabi: None ise HMK/İYUK/CMK için True, İİK için False alınır.
            Adli tatilde görülen işlerde (ör. HMK m. 103 kapsamındaki işler) False verilebilir.
        yarim_gunleri_tatil_say: True ise 28 Ekim ve bayram arifeleri tatil kabul edilerek
            sonraki iş gününe uzatılır (Yargıtay yerleşik içtihadı).
        ek_tatiller: İdari tatil veya kapsanmayan yıllar için ek tatil tarihleri.
    """
    if sure < 0:
        raise ValueError("Süre negatif olamaz.")

    birim_enum = birim if isinstance(birim, SureBirimi) else SureBirimi(birim.lower())
    kanun_enum = kanun if isinstance(kanun, UsulKanunu) else UsulKanunu(kanun.lower())

    if adli_tatil_tabi is None:
        adli_tatil_tabi = kanun_enum != UsulKanunu.IIK

    adimlar: list[str] = []

    if e_tebligat:
        teblig_tarihi = e_tebligat_teblig_tarihi(tarih)
        adimlar.append(
            f"UETS ulaşma tarihi {tarih.strftime('%d.%m.%Y')} -> Tebligat K. m. 7/a (+5 gün) "
            f"uyarınca tebliğ tarihi: {teblig_tarihi.strftime('%d.%m.%Y')}."
        )
    else:
        teblig_tarihi = tarih
        adimlar.append(f"Başlangıç (tebliğ/tefhim) tarihi: {teblig_tarihi.strftime('%d.%m.%Y')}.")

    ham_son_gun = _ham_son_gun_hesapla(teblig_tarihi, sure, birim_enum)
    adimlar.append(
        f"{sure} {birim_enum.value} eklenerek bulunan ham son gün: {ham_son_gun.strftime('%d.%m.%Y')}."
    )

    hedef = ham_son_gun
    adli_tatil_uzamasi = False
    tatil_uzamasi = False

    uzatma_gunu = _adli_tatil_uzatma_gunu(kanun_enum)
    if adli_tatil_tabi and uzatma_gunu is not None and adli_tatil_mi(hedef):
        adli_tatil_bitis = date(hedef.year, 8, 31)
        hedef = adli_tatil_bitis + timedelta(days=uzatma_gunu)
        adli_tatil_uzamasi = True
        kanun_dayanak = {
            UsulKanunu.HMK: "HMK m. 104 (+7 gün)",
            UsulKanunu.IYUK: "İYUK m. 8/3 (+7 gün)",
            UsulKanunu.CMK: "CMK m. 331/4 (+3 gün)",
        }[kanun_enum]
        adimlar.append(
            f"Ham son gün adli tatile (20 Temmuz - 31 Ağustos) denk geldiğinden "
            f"{kanun_dayanak} uyarınca {hedef.strftime('%d.%m.%Y')} tarihine uzadı."
        )

    ek_tatil_listesi = list(ek_tatiller) if ek_tatiller else None
    if not is_gunu_mu(
        hedef,
        yarim_gunleri_tatil_say=yarim_gunleri_tatil_say,
        ek_tatiller=ek_tatil_listesi,
    ):
        sebep_parcalari: list[str] = []
        if hafta_sonu_mu(hedef):
            gun_adi = "Cumartesi" if hedef.weekday() == 5 else "Pazar"
            sebep_parcalari.append(gun_adi)
        tatil = resmi_tatil_bilgisi(
            hedef,
            yarim_gunleri_tatil_say=yarim_gunleri_tatil_say,
            ek_tatiller=ek_tatil_listesi,
        )
        if tatil is not None:
            sebep_parcalari.append(tatil.ad)
        sebep = " / ".join(sebep_parcalari)

        yeni_hedef = sonraki_is_gunu(
            hedef,
            yarim_gunleri_tatil_say=yarim_gunleri_tatil_say,
            ek_tatiller=ek_tatil_listesi,
        )
        adimlar.append(
            f"{hedef.strftime('%d.%m.%Y')} ({sebep}) çalışma günü olmadığından "
            f"ilk iş günü olan {yeni_hedef.strftime('%d.%m.%Y')} tarihine uzadı."
        )
        hedef = yeni_hedef
        tatil_uzamasi = True

    return SureSonucu(
        giris_tarihi=tarih,
        teblig_tarihi=teblig_tarihi,
        e_tebligat=e_tebligat,
        sure=sure,
        birim=birim_enum,
        kanun=kanun_enum,
        ham_son_gun=ham_son_gun,
        kesin_son_gun=hedef,
        adli_tatil_uzamasi=adli_tatil_uzamasi,
        tatil_uzamasi=tatil_uzamasi,
        adimlar=adimlar,
    )
