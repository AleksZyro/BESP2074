import unittest

from besp.loader import build_region_key, normalize_region_fragment


class RegionKeyNormalizationTests(unittest.TestCase):
    def test_repeated_whitespace(self):
        self.assertEqual("north south", normalize_region_fragment(" North      South "))

    def test_mixed_whitespace(self):
        self.assertEqual("north south", normalize_region_fragment("North\t\nSouth"))

    def test_punctuation(self):
        self.assertEqual("north and south", normalize_region_fragment("North / & - South"))

    def test_key_normalization(self):
        self.assertEqual("DEU::north south", build_region_key(" deu ", "North     South"))
