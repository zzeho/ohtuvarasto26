"""Unit tests for warehouse inventory behavior."""

import unittest
from varasto import Varasto


class TestVarasto(unittest.TestCase):
    """Verify the Varasto inventory operations."""

    def setUp(self):
        """Create an empty warehouse for each test."""
        self.varasto = Varasto(10)

    def test_konstruktori_luo_tyhjan_varaston(self):
        """Initialize a new warehouse with no stock."""
        # https://docs.python.org/3/library/unittest.html#unittest.TestCase.assertAlmostEqual
        self.assertAlmostEqual(self.varasto.saldo, 0)

    def test_varastolla_virheellinen_tilavuus(self):
        """Reset a warehouse with invalid capacity."""
        self.varasto = Varasto(-1, 10)

        self.assertAlmostEqual(self.varasto.tilavuus, 0)

    def test_uudella_varastolla_oikea_tilavuus(self):
        """Keep the supplied capacity."""
        self.assertAlmostEqual(self.varasto.tilavuus, 10)

    def test_lisays_lisaa_saldoa(self):
        """Increase the stock when adding items."""
        self.varasto.lisaa_varastoon(8)

        self.assertAlmostEqual(self.varasto.saldo, 8)

    def test_virheellinen_alkusaldo(self):
        """Reset a negative initial stock to zero."""
        self.varasto = Varasto(10, -2)

        self.assertAlmostEqual(self.varasto.saldo, 0)

    def test_oikea_alkusaldo(self):
        """Keep an initial stock within capacity."""
        self.varasto = Varasto(10, 5)

        self.assertAlmostEqual(self.varasto.saldo, 5)

    def test_liian_suuri_alkusaldo(self):
        """Cap the initial stock at the warehouse capacity."""
        self.varasto = Varasto(10, 15)

        self.assertAlmostEqual(self.varasto.saldo, 10)

    def test_negatiivinen_maara(self):
        """Ignore attempts to add a negative amount."""
        self.varasto.lisaa_varastoon(-1)

        self.assertAlmostEqual(self.varasto.saldo, 0)

    def test_mahtuuko(self):
        """Cap stock additions at the warehouse capacity."""
        self.varasto = Varasto(10, 5)

        self.varasto.lisaa_varastoon(6)

        self.assertAlmostEqual(self.varasto.saldo, 10)

    def test_lisays_lisaa_pienentaa_vapaata_tilaa(self):
        """Reduce free capacity when stock is added."""
        self.varasto.lisaa_varastoon(8)

        # vapaata tilaa pitäisi vielä olla tilavuus-lisättävä määrä eli 2
        self.assertAlmostEqual(self.varasto.paljonko_mahtuu(), 2)

    def test_ottaminen_palauttaa_oikean_maaran(self):
        """Return the requested amount when enough stock is available."""
        self.varasto.lisaa_varastoon(8)

        saatu_maara = self.varasto.ota_varastosta(2)

        self.assertAlmostEqual(saatu_maara, 2)

    def test_ottaminen_lisaa_tilaa(self):
        """Increase free capacity when stock is removed."""
        self.varasto.lisaa_varastoon(8)

        self.varasto.ota_varastosta(2)

        # varastossa pitäisi olla tilaa 10 - 8 + 2 eli 4
        self.assertAlmostEqual(self.varasto.paljonko_mahtuu(), 4)

    def test_virheellisen_maaran_ottaminen(self):
        """Ignore attempts to remove a negative amount."""
        self.varasto = Varasto(10)

        self.varasto.ota_varastosta(-1)

        self.assertAlmostEqual(self.varasto.saldo, 0)

    def test_liikaa_ottaminen(self):
        """Empty the warehouse when removing more than the available stock."""
        self.varasto = Varasto(10)

        self.varasto.ota_varastosta(15)

        self.assertAlmostEqual(self.varasto.saldo, 0)

    def test_onko_tilaa_jaljella(self):
        """Include stock and free capacity in the string representation."""
        self.varasto = Varasto(10, 4)

        self.assertEqual(str(self.varasto), "saldo = 4, vielä tilaa 6")
