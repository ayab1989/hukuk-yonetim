import io
import json
import unittest
from contextlib import redirect_stdout

from hukuk_yonetim.cli import main


class CliTest(unittest.TestCase):
    def test_hesapla_json_cikti(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            kod = main(
                [
                    "hesapla",
                    "--tarih",
                    "15.07.2026",
                    "--sure",
                    "14",
                    "--birim",
                    "gun",
                    "--kanun",
                    "hmk",
                    "--json",
                ]
            )
        self.assertEqual(kod, 0)
        veri = json.loads(buf.getvalue())
        self.assertEqual(veri["kesin_son_gun"], "2026-09-07")
        self.assertTrue(veri["adli_tatil_uzamasi"])

    def test_tatiller_json_cikti(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            kod = main(["tatiller", "--yil", "2026", "--json"])
        self.assertEqual(kod, 0)
        veri = json.loads(buf.getvalue())
        self.assertGreaterEqual(len(veri), 15)


if __name__ == "__main__":
    unittest.main()
