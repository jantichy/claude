"""Sazba textu slajdu v `skills/deck/slides.py`: slovo se spojovníkem se na konci řádku nedělí.

Pravidlo drží `~/Context/Text/typography.md`, *Mezery*: v HTML se slovo obalí
`white-space:nowrap`, adresy a identifikátory se neváží.
"""

import importlib.util
import unittest
from pathlib import Path

SLIDES = Path.home() / ".claude/skills/deck/slides.py"
WRAP = '<span style="white-space:nowrap">'


def load():
    spec = importlib.util.spec_from_file_location("slides_module", SLIDES)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class SlovoSeSpojovnikem(unittest.TestCase):
    """Slovo se spojovníkem drží pohromadě, adresa, cesta ani kód ne."""

    def setUp(self):
        self.nb = load().nb

    def test_slovo_ve_vete_se_obali(self):
        self.assertIn(WRAP + "e-mail</span>", self.nb("Pošlete nám e-mail."))

    def test_vice_spojovniku_je_jedno_slovo(self):
        self.assertIn(WRAP + "Brandýs-nad-Labem</span>", self.nb("Brandýs-nad-Labem"))

    def test_slovo_na_konci_vety_pred_teckou_se_obali(self):
        self.assertTrue(self.nb("Máme e-shop.").endswith(WRAP + "e-shop</span>."))

    def test_adresa_se_neobali(self):
        for text in (
            "Viz www.e-shop.cz dnes",
            "Viz e-shop.cz dnes",
            "Viz /cesta/e-shop dnes",
        ):
            self.assertNotIn(WRAP, self.nb(text), text)

    def test_zavinac_a_jmeno_souboru_se_neobali(self):
        for text in ("Pište na info@e-shop.cz", "Soubor e-shop_v2.json"):
            self.assertNotIn(WRAP, self.nb(text), text)

    def test_obsah_code_se_neobali(self):
        self.assertNotIn(WRAP, self.nb("Spusť <code>npm run e-shop</code> hned"))

    def test_za_code_se_zase_obaluje(self):
        self.assertIn(WRAP + "e-mail</span>", self.nb("<code>x</code> a e-mail"))

    def test_pomlcka_a_minus_slovo_nevazou(self):
        self.assertNotIn(WRAP, self.nb("Praha – Brno, pokles −3 %"))

    def test_druhy_pruchod_neobaluje_znovu(self):
        once = self.nb("Pošlete e-mail")
        self.assertEqual(once.count(WRAP), 1)
        self.assertEqual(self.nb(once).count(WRAP), 1)

    def test_nezlomitelne_mezery_zustavaji(self):
        self.assertIn("v&nbsp;" + WRAP + "e-shopu</span>", self.nb("Nakupte v e-shopu"))


if __name__ == "__main__":
    unittest.main()
