"""Test the warehouse inventory model."""

import unittest
from varasto import Varasto


class TestVarasto(unittest.TestCase):
    """Test warehouse capacity and stock operations."""

    def setUp(self):
        """Create an empty warehouse for each test."""
        self.varasto = Varasto(10)

    def test_konstruktori_luo_tyhjan_varaston(self):
        """The constructor creates an empty warehouse."""
        # https://docs.python.org/3/library/unittest.html#unittest.TestCase.assertAlmostEqual
        self.assertAlmostEqual(self.varasto.saldo, 0)

    def test_varastolla_virheellinen_tilavuus(self):
        """An invalid capacity is reset to zero."""
        self.varasto = Varasto(-1, 10)

        self.assertAlmostEqual(self.varasto.tilavuus, 0)

    def test_uudella_varastolla_oikea_tilavuus(self):
        """The constructor stores the capacity."""
        self.assertAlmostEqual(self.varasto.tilavuus, 10)

    def test_lisays_lisaa_saldoa(self):
        """Adding stock increases the balance."""
        self.varasto.lisaa_varastoon(8)

        self.assertAlmostEqual(self.varasto.saldo, 8)

    def test_virheellinen_alkusaldo(self):
        """An invalid initial balance is reset to zero."""
        self.varasto = Varasto(10, -2)

        self.assertAlmostEqual(self.varasto.saldo, 0)

    def test_oikea_alkusaldo(self):
        """The constructor stores a valid initial balance."""
        self.varasto = Varasto(10, 5)

        self.assertAlmostEqual(self.varasto.saldo, 5)

    def test_liian_suuri_alkusaldo(self):
        """An oversized initial balance is capped at capacity."""
        self.varasto = Varasto(10, 15)

        self.assertAlmostEqual(self.varasto.saldo, 10)

    def test_negatiivinen_maara(self):
        """Negative additions do not change the balance."""
        self.varasto.lisaa_varastoon(-1)

        self.assertAlmostEqual(self.varasto.saldo, 0)

    def test_mahtuuko(self):
        """An addition larger than capacity fills the warehouse."""
        self.varasto = Varasto(10, 5)

        self.varasto.lisaa_varastoon(6)

        self.assertAlmostEqual(self.varasto.saldo, 10)

    def test_lisays_lisaa_pienentaa_vapaata_tilaa(self):
        """Adding stock reduces the remaining capacity."""
        self.varasto.lisaa_varastoon(8)

        # vapaata tilaa pitäisi vielä olla tilavuus-lisättävä määrä eli 2
        self.assertAlmostEqual(self.varasto.paljonko_mahtuu(), 2)

    def test_ottaminen_palauttaa_oikean_maaran(self):
        """Removing stock returns the removed amount."""
        self.varasto.lisaa_varastoon(8)

        saatu_maara = self.varasto.ota_varastosta(2)

        self.assertAlmostEqual(saatu_maara, 2)

    def test_ottaminen_lisaa_tilaa(self):
        """Removing stock increases the remaining capacity."""
        self.varasto.lisaa_varastoon(8)

        self.varasto.ota_varastosta(2)

        # varastossa pitäisi olla tilaa 10 - 8 + 2 eli 4
        self.assertAlmostEqual(self.varasto.paljonko_mahtuu(), 4)

    def test_virheellisen_maaran_ottaminen(self):
        """Negative removals do not change the balance."""
        self.varasto = Varasto(10)

        self.varasto.ota_varastosta(-1)

        self.assertAlmostEqual(self.varasto.saldo, 0)

    def test_liikaa_ottaminen(self):
        """Removing too much empties the warehouse."""
        self.varasto = Varasto(10)

        self.varasto.ota_varastosta(15)

        self.assertAlmostEqual(self.varasto.saldo, 0)

    def test_onko_tilaa_jaljella(self):
        """The string representation reports stock and free capacity."""
        self.varasto = Varasto(10, 4)

        self.assertEqual(str(self.varasto), "saldo = 4, vielä tilaa 6")
