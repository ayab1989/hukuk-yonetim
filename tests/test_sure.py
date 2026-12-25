from datetime import date
import unittest

from hukuk_yonetim.sure import (
    SureBirimi,
    UsulKanunu,
    e_tebligat_teblig_tarihi,
    sure_hesapla,
)


class SureHesaplaTest(unittest.TestCase):
    def test_hmk_basit_gun_suresi(self) -> None:
        # 2026-12-07 Pazartesi + 14 gun = 2026-12-21 Pazartesi
        sonuc = sure_hesapla(date(2026, 12, 7), 14, SureBirimi.GUN, kanun=UsulKanunu.HMK)
        self.assertEqual(sonuc.kesin_son_gun, date(2026, 12, 21))
        self.assertFalse(sonuc.adli_tatil_uzamasi)
        self.assertFalse(sonuc.tatil_uzamasi)

    def test_hafta_sonu_uzamasi(self) -> None:
        # 2026-12-12 Cumartesi + 14 gun = 2026-12-26 Cumartesi -> 2026-12-28 Pazartesi
        sonuc = sure_hesapla(date(2026, 12, 12), 14, "gun", kanun="hmk")
        self.assertEqual(sonuc.ham_son_gun, date(2026, 12, 26))
        self.assertEqual(sonuc.kesin_son_gun, date(2026, 12, 28))
        self.assertTrue(sonuc.tatil_uzamasi)

    def test_e_tebligat_bes_gun_kurali(self) -> None:
        # 2026-12-01 ulasma -> 2026-12-06 teblig -> +2 hafta = 2026-12-20 Pazar -> 2026-12-21 Pazartesi
        self.assertEqual(e_tebligat_teblig_tarihi(date(2026, 12, 1)), date(2026, 12, 6))
        sonuc = sure_hesapla(
            date(2026, 12, 1),
            2,
            SureBirimi.HAFTA,
            kanun=UsulKanunu.HMK,
            e_tebligat=True,
        )
        self.assertEqual(sonuc.teblig_tarihi, date(2026, 12, 6))
        self.assertEqual(sonuc.ham_son_gun, date(2026, 12, 20))
        self.assertEqual(sonuc.kesin_son_gun, date(2026, 12, 21))

    def test_hmk_adli_tatil_uzamasi_2026(self) -> None:
        # 2026-07-15 + 14 gun = 2026-07-29 (adli tatil) -> 2026-09-07 Pazartesi
        sonuc = sure_hesapla(date(2026, 7, 15), 14, SureBirimi.GUN, kanun=UsulKanunu.HMK)
        self.assertEqual(sonuc.kesin_son_gun, date(2026, 9, 7))
        self.assertTrue(sonuc.adli_tatil_uzamasi)
        self.assertFalse(sonuc.tatil_uzamasi)

    def test_hmk_adli_tatil_uzamasi_hafta_sonuna_denk_gelirse_2025(self) -> None:
        # 2025-09-07 Pazar oldugundan 2025-09-08 Pazartesiye uzar
        sonuc = sure_hesapla(date(2025, 7, 16), 14, SureBirimi.GUN, kanun=UsulKanunu.HMK)
        self.assertEqual(sonuc.kesin_son_gun, date(2025, 9, 8))
        self.assertTrue(sonuc.adli_tatil_uzamasi)
        self.assertTrue(sonuc.tatil_uzamasi)

    def test_iyuk_calismaya_ara_verme(self) -> None:
        # 2026-07-01 + 30 gun = 2026-07-31 -> IYUK m. 8/3 ile 2026-09-07
        sonuc = sure_hesapla(date(2026, 7, 1), 30, SureBirimi.GUN, kanun=UsulKanunu.IYUK)
        self.assertEqual(sonuc.kesin_son_gun, date(2026, 9, 7))
        self.assertTrue(sonuc.adli_tatil_uzamasi)

    def test_cmk_adli_tatil_uc_gun_uzar(self) -> None:
        # 2026-07-20 + 2 hafta = 2026-08-03 -> CMK m. 331/4 ile 2026-09-03 Persembe
        sonuc = sure_hesapla(date(2026, 7, 20), 2, SureBirimi.HAFTA, kanun=UsulKanunu.CMK)
        self.assertEqual(sonuc.kesin_son_gun, date(2026, 9, 3))
        self.assertTrue(sonuc.adli_tatil_uzamasi)

    def test_iik_adli_tatil_uygulanmaz(self) -> None:
        # Icralarda adli tatil uygulanmaz: 2026-07-20 + 7 gun = 2026-07-27 Pazartesi
        sonuc = sure_hesapla(date(2026, 7, 20), 7, SureBirimi.GUN, kanun=UsulKanunu.IIK)
        self.assertEqual(sonuc.kesin_son_gun, date(2026, 7, 27))
        self.assertFalse(sonuc.adli_tatil_uzamasi)

    def test_hmk_ivedi_is_adli_tatil_haric(self) -> None:
        # HMK m. 103 kapsamindaki islerde adli_tatil_tabi=False verilebilir
        sonuc = sure_hesapla(
            date(2026, 7, 15),
            14,
            SureBirimi.GUN,
            kanun=UsulKanunu.HMK,
            adli_tatil_tabi=False,
        )
        self.assertEqual(sonuc.kesin_son_gun, date(2026, 7, 29))
        self.assertFalse(sonuc.adli_tatil_uzamasi)

    def test_ay_sonu_hmk_92_2(self) -> None:
        # 31 Ocak 2026 + 1 ay = 28 Subat 2026 (Cumartesi) -> 2 Mart 2026 Pazartesi
        sonuc = sure_hesapla(date(2026, 1, 31), 1, SureBirimi.AY, kanun=UsulKanunu.HMK)
        self.assertEqual(sonuc.ham_son_gun, date(2026, 2, 28))
        self.assertEqual(sonuc.kesin_son_gun, date(2026, 3, 2))

    def test_artik_yil_hmk_92_2(self) -> None:
        # 29 Subat 2024 + 1 yil = 28 Subat 2025 (Cuma)
        sonuc = sure_hesapla(date(2024, 2, 29), 1, SureBirimi.YIL, kanun=UsulKanunu.HMK)
        self.assertEqual(sonuc.ham_son_gun, date(2025, 2, 28))
        self.assertEqual(sonuc.kesin_son_gun, date(2025, 2, 28))

    def test_negatif_sure_hatasi(self) -> None:
        with self.assertRaises(ValueError):
            sure_hesapla(date(2026, 12, 1), -5)


if __name__ == "__main__":
    unittest.main()
