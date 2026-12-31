import json
import sys
import unittest

sys.path.insert(0, "tools")
from outfit_export import csv_cell, export_outfits_csv, export_outfits_json
from outfits import Outfit


class TestOutfitExport(unittest.TestCase):
    def test_csv_cell_guards_formulas(self):
        self.assertEqual(csv_cell("=Suit"), "'=Suit")
        self.assertEqual(csv_cell("Navy Blazer"), "Navy Blazer")

    def test_export_sorts_and_validates_pieces(self):
        outfits = [
            Outfit(name="=Charcoal Suit", occasion="formal", pieces=3),
            Outfit(name="Chinos & Oxford", occasion="casual", pieces=2),
        ]
        lines = export_outfits_csv(outfits).strip().splitlines()
        self.assertEqual(lines[0], "occasion,name,pieces")
        self.assertEqual(lines[1], "casual,Chinos & Oxford,2")
        self.assertEqual(lines[2], "formal,'=Charcoal Suit,3")
        parsed = json.loads(export_outfits_json(outfits))
        self.assertEqual(list(parsed.keys()), ["casual", "formal"])

        with self.assertRaises(ValueError):
            export_outfits_csv([Outfit(name="Empty", occasion="casual", pieces=0)])


if __name__ == "__main__":
    unittest.main()
