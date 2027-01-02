import unittest

from cathpro_cp import ZINC_RIBBON_PROFILES
from cathpro_cp.mcp_server import _RFQ, _SEARCH, _load_db, _reference, call_tool


def search(code):
    return call_tool("search_cathpro_anodes", {"query": code})


def draft(code, quantity):
    return call_tool("generate_cathpro_rfq_package", {
        "sku_or_product": code, "quantity": quantity,
        "destination_country": "United States", "include_links": True,
    })


class EnquiryReferences(unittest.TestCase):
    def test_exact_matches_and_units(self):
        self.assertEqual(len(_RFQ), 215)
        self.assertEqual(len(_load_db()["skus"]), 180)
        self.assertEqual(len({_reference(x["sku"]) for x in _load_db()["skus"]}), 180)
        for row in _load_db()["skus"]:
            self.assertIn(_reference(row["sku"]), _RFQ)
        for key, entry in _RFQ.items():
            with self.subTest(key=key):
                result = search(key.lower())
                self.assertEqual(result["matches"], [entry])
                self.assertIn("supplier", result)
                self.assertNotIn("manufacturer", result)
                unit = entry["reference_unit"]
                quantity = "1 " + ("pcs" if unit == "confirm" else unit)
                self.assertTrue(draft(key, quantity)["reference_found"])
                bad = draft(key, "1 pcs" if unit == "m" else "1.5 m")
                self.assertEqual(bad["status"], "needs_details")
                self.assertNotIn("email_draft", bad)

    def test_aliases_are_search_only(self):
        for code, current in _SEARCH["aliases"].items():
            self.assertEqual(search(code)["matches"], [_RFQ[current]])
            self.assertIn("drawing", search(code)["scope"])
            self.assertEqual(draft(code, "2 pcs")["status"], "needs_details")
        for code in ("CP-MMO-T2510EPC STANDARD", "CP-MMO-T2510 EPC STANDARD"):
            self.assertEqual(search(code)["matches"], [_RFQ["CP-MMO-T2510"]])
            self.assertEqual(draft(code, "2 pcs")["status"], "needs_details")

    def test_profiles_and_supply_form(self):
        for old, new in zip(("ZR-01", "ZR-02", "ZR-03", "ZR-04"),
                            ("ZR-SUP-II", "ZR-PLS-II", "ZR-STD-II", "ZR-JNR-II")):
            self.assertEqual(ZINC_RIBBON_PROFILES[old], ZINC_RIBBON_PROFILES[new])
            self.assertEqual(ZINC_RIBBON_PROFILES[new]["unit_mass_kg_per_m"],
                             _RFQ[new]["standard_kg_per_m"])
        self.assertEqual(draft("ZR-STD-II", "5.5 ft")["requested_quantity"], "5.5 ft")
        self.assertIn("Bare casting", draft("AZ63B-32D5", "2 pcs")["draft"])
        self.assertIn("Filled bag", draft("AZ63B-32D5", "2 sets")["draft"])
        self.assertEqual(draft("HP-32D5", "2 sets")["status"], "needs_details")
        self.assertEqual(draft("PKG-HP-32D5", "2 pcs")["status"], "needs_details")
        self.assertIn("FOB Qingdao", draft("HP-32D5", "2 pcs")["draft"])
        self.assertIn("AD/CVD", draft("PKG-HP-32D5", "2 sets")["draft"])
        self.assertEqual(draft("CP-REF-CSE-PERM", "2.5 ft")["status"], "needs_details")
