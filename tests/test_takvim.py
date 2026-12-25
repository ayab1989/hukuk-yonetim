from datetime import date
import unittest

from hukuk_yonetim.takvim import (
    TatilGunu,
    adli_tatil_mi,
    is_gunu_mu,
    resmi_tatil_bilgisi,
    resmi_tatil_mi,
    sonraki_is_gunu,
    yilin_tatilleri,
)


class TakvimTest(unittest.TestCase):
    def test_sabit_resmi_tatiller(self) -> None:
        self.assertTrue(resmi_tatil_mi(date(2026, 1, 1)))
        self.assertTrue(resmi_tatil_mi(date(2026, 4, 23)))
        self.assertTrue(resmi_tatil_mi(date(2026, 5, 1)))
        self.assertTrue(resmi_tatil_mi(date(2026, 5, 19)))
        self.assertTrue(resmi_tatil_mi(date(2026, 7, 15)))
        self.assertTrue(resmi_tatil_mi(date(2026, 8, 30)))
        self.assertTrue(resmi_tatil_mi(date(2026, 10, 29)))

    def test_yarim_gun_ayari(self) -> None:
        # 28 Ekim 2026 Carsamba (yarim gun)
        self.assertTrue(resmi_tatil_mi(date(2026, 10, 28), yarim_gunleri_tatil_say=True))
        self.assertFalse(resmi_tatil_mi(date(2026, 10, 28), yarim_gunleri_tatil_say=False))
        self.assertEqual(sonraki_is_gunu(date(2026, 10, 28)), date(2026, 10, 30))

    def test_ramazan_bayrami_ve_arife_2026(self) -> None:
        # 19 Mart arife, 20-22 Mart bayram -> ilk is gunu 23 Mart Pazartesi
        self.assertEqual(sonraki_is_gunu(date(2026, 3, 19)), date(2026, 3, 23))
        self.assertEqual(
            sonraki_is_gunu(date(2026, 3, 19), yarim_gunleri_tatil_say=False),
            date(2026, 3, 19),
        )

    def test_kurban_bayrami_2026(self) -> None:
        # 26 Mayis arife, 27-30 Mayis bayram, 31 Mayis Pazar -> 1 Haziran Pazartesi
        self.assertEqual(sonraki_is_gunu(date(2026, 5, 26)), date(2026, 6, 1))

    def test_cakisan_tatil_2027_19_mayis(self) -> None:
        # 19 Mayis 2027 hem 19 Mayis hem Kurban Bayrami 4. gun
        bilgi = resmi_tatil_bilgisi(date(2027, 5, 19))
        self.assertIsNotNone(bilgi)
        assert bilgi is not None
        self.assertIn("Atatürk", bilgi.ad)
        self.assertIn("Kurban Bayramı", bilgi.ad)
        self.assertFalse(bilgi.yarim_gun)

    def test_ek_tatiller_destegi(self) -> None:
        ek = [date(2026, 11, 2), TatilGunu(date(2026, 11, 3), "İdari Tatil")]
        self.assertFalse(is_gunu_mu(date(2026, 11, 2), ek_tatiller=ek))
        self.assertEqual(sonraki_is_gunu(date(2026, 11, 2), ek_tatiller=ek), date(2026, 11, 4))

    def test_adli_tatil_sinirlari(self) -> None:
        self.assertFalse(adli_tatil_mi(date(2026, 7, 19)))
        self.assertTrue(adli_tatil_mi(date(2026, 7, 20)))
        self.assertTrue(adli_tatil_mi(date(2026, 8, 31)))
        self.assertFalse(adli_tatil_mi(date(2026, 9, 1)))

    def test_yilin_tatilleri_sirali(self) -> None:
        tatiller = yilin_tatilleri(2026)
        tarihler = [t.tarih for t in tatiller]
        self.assertEqual(tarihler, sorted(tarihler))


if __name__ == "__main__":
    unittest.main()
