"""Komut satırı arayüzü (hukuk-sure)."""

from __future__ import annotations

import argparse
from datetime import date
import json
import sys

from hukuk_yonetim import __version__
from hukuk_yonetim.sure import SureBirimi, UsulKanunu, sure_hesapla
from hukuk_yonetim.takvim import yilin_tatilleri


def _tarih_cozumle(deger: str) -> date:
    """YYYY-AA-GG veya GG.AA.YYYY biçimindeki tarihi date nesnesine çevirir."""
    temiz = deger.strip()
    if "." in temiz:
        gun, ay, yil = temiz.split(".")
        return date(int(yil), int(ay), int(gun))
    return date.fromisoformat(temiz)


def _arg_parser_olustur() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hukuk-sure",
        description="Türk usul hukuku süre, e-tebligat (UETS), resmî tatil ve adli tatil hesaplayıcı.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    alt = parser.add_subparsers(dest="komut", required=True)

    p_hesapla = alt.add_parser("hesapla", help="Verilen tarihe göre kesin son günü hesaplar.")
    p_hesapla.add_argument(
        "--tarih",
        required=True,
        help="Tebliğ/tefhim tarihi (YYYY-AA-GG veya GG.AA.YYYY). --e-tebligat ile UETS ulaşma tarihi.",
    )
    p_hesapla.add_argument("--sure", required=True, type=int, help="Süre miktarı (ör. 14, 2, 1).")
    p_hesapla.add_argument(
        "--birim",
        choices=[b.value for b in SureBirimi],
        default=SureBirimi.GUN.value,
        help="Süre birimi (varsayılan: gun).",
    )
    p_hesapla.add_argument(
        "--kanun",
        choices=[k.value for k in UsulKanunu],
        default=UsulKanunu.HMK.value,
        help="Uygulanacak usul kanunu (varsayılan: hmk).",
    )
    p_hesapla.add_argument(
        "--e-tebligat",
        action="store_true",
        help="Tarihi UETS'ye ulaşma tarihi sayar ve +5 gün kuralını uygular.",
    )
    p_hesapla.add_argument(
        "--adli-tatil-haric",
        action="store_true",
        help="Adli tatilde görülen işler için (ör. HMK m. 103) adli tatil uzamasını devre dışı bırakır.",
    )
    p_hesapla.add_argument(
        "--yarim-gun-is-gunu",
        action="store_true",
        help="28 Ekim ve bayram arifelerini tam iş günü olarak değerlendirir.",
    )
    p_hesapla.add_argument("--json", action="store_true", help="Çıktıyı JSON biçiminde verir.")

    p_tatil = alt.add_parser("tatiller", help="Belirtilen yılın Türkiye resmî tatillerini listeler.")
    p_tatil.add_argument("--yil", required=True, type=int, help="Takvim yılı (ör. 2026).")
    p_tatil.add_argument(
        "--yarim-gun-haric",
        action="store_true",
        help="Yarım gün resmî tatilleri (arifeleri) gizler.",
    )
    p_tatil.add_argument("--json", action="store_true", help="Çıktıyı JSON biçiminde verir.")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _arg_parser_olustur()
    args = parser.parse_args(argv)

    if args.komut == "hesapla":
        try:
            giris_tarihi = _tarih_cozumle(args.tarih)
        except ValueError:
            print("Hata: Tarih YYYY-AA-GG veya GG.AA.YYYY biçiminde olmalıdır.", file=sys.stderr)
            return 2

        adli_tatil_tabi = False if args.adli_tatil_haric else None
        sonuc = sure_hesapla(
            giris_tarihi,
            args.sure,
            args.birim,
            kanun=args.kanun,
            e_tebligat=args.e_tebligat,
            adli_tatil_tabi=adli_tatil_tabi,
            yarim_gunleri_tatil_say=not args.yarim_gun_is_gunu,
        )

        if args.json:
            print(
                json.dumps(
                    {
                        "giris_tarihi": sonuc.giris_tarihi.isoformat(),
                        "teblig_tarihi": sonuc.teblig_tarihi.isoformat(),
                        "e_tebligat": sonuc.e_tebligat,
                        "sure": sonuc.sure,
                        "birim": sonuc.birim.value,
                        "kanun": sonuc.kanun.value,
                        "ham_son_gun": sonuc.ham_son_gun.isoformat(),
                        "kesin_son_gun": sonuc.kesin_son_gun.isoformat(),
                        "adli_tatil_uzamasi": sonuc.adli_tatil_uzamasi,
                        "tatil_uzamasi": sonuc.tatil_uzamasi,
                        "adimlar": sonuc.adimlar,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0

        print(f"Kesin Son Gün : {sonuc.kesin_son_gun.strftime('%d.%m.%Y')} ({sonuc.kanun.value.upper()})")
        print(f"Ham Son Gün   : {sonuc.ham_son_gun.strftime('%d.%m.%Y')}")
        print("Hesaplama Adımları:")
        for adim in sonuc.adimlar:
            print(f"  - {adim}")
        return 0

    if args.komut == "tatiller":
        tatiller = yilin_tatilleri(args.yil, yarim_gunleri_dahil_et=not args.yarim_gun_haric)
        if args.json:
            print(
                json.dumps(
                    [
                        {
                            "tarih": t.tarih.isoformat(),
                            "ad": t.ad,
                            "yarim_gun": t.yarim_gun,
                        }
                        for t in tatiller
                    ],
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0

        print(f"{args.yil} Yılı Resmî Tatilleri ({len(tatiller)} gün):")
        for t in tatiller:
            etiket = " [Yarım Gün]" if t.yarim_gun else ""
            print(f"  - {t.tarih.strftime('%d.%m.%Y')} : {t.ad}{etiket}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
