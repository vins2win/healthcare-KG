import random
import unittest

from hckg import drift, extraction
from hckg.discovery import discover, name_prior
from hckg.sources import LOCAL, NONE, SENSITIVE, Column, generate_source, shaped_local_pool
from hckg.terminology import (SYSTEMS, build, format_ok, luhn_digit, normalise, pzn_digit, verhoeff_digit,
                              verhoeff_ok)


class CheckDigits(unittest.TestCase):
    def test_published_examples(self):
        self.assertEqual(luhn_digit("4548"), 4)          # LOINC 4548-4 (HbA1c)
        self.assertEqual(luhn_digit("2345"), 7)          # LOINC 2345-7 (glucose)
        self.assertTrue(verhoeff_ok("44054006"))         # SNOMED CT 44054006
        self.assertEqual(verhoeff_digit("4405400"), 6)
        self.assertEqual(pzn_digit("0123456"), 112 % 11)

    def test_formats(self):
        self.assertTrue(format_ok("LOINC", "4548-4"))
        self.assertFalse(format_ok("LOINC", "4548-5"))
        self.assertTrue(format_ok("SNOMED", "44054006"))
        self.assertFalse(format_ok("SNOMED", "44054007"))
        self.assertTrue(format_ok("ATC", "A10BA02"))
        self.assertEqual(normalise(" e119 "), "E11.9")


class Terminology(unittest.TestCase):
    def test_versions_evolve_and_generated_codes_are_valid(self):
        t = build(0)
        for s in SYSTEMS:
            vs = t.versions[s]
            self.assertTrue(vs[0] - vs[-1] and vs[-1] - vs[0], s)
            self.assertTrue(all(format_ok(s, c) for c in list(vs[-1])[:200]), s)

    def test_house_codes_never_resolve(self):
        t = build(1)
        pool = shaped_local_pool(t, "ICD10GM", 50, random.Random(0))
        self.assertTrue(all(format_ok("ICD10GM", c) for c in pool))
        self.assertFalse(set(pool) & t.known())


class Discovery(unittest.TestCase):
    def setUp(self):
        self.t = build(2)

    def test_gated_fingerprint_never_sends_sensitive_values(self):
        r = random.Random(3)
        for i in range(10):
            for c in generate_source(self.t, r, i, naming="cryptic").columns:
                d = discover("FP-GATED", c, self.t, 50, random.Random(i))
                if c.kind in SENSITIVE:
                    self.assertEqual(d.sent, [], c.kind)
                a = discover("FP-ALL", c, self.t, 50, random.Random(i))
                if c.kind == "PATIENT_ID":
                    self.assertTrue(a.sent)

    def test_version_recovered_from_codes_not_names(self):
        r = random.Random(4)
        from hckg.sources import code_values
        vals = code_values(self.t, "LOINC", 2, 2000, r, 0.0)
        d = discover("FP-GATED", Column("X_01", "LOINC", 2, vals), self.t, 200, random.Random(0))
        self.assertEqual((d.label, d.version), ("LOINC", 2))
        self.assertEqual(discover("PATTERN", Column("X_01", "LOINC", 2, vals), self.t, 200, r).version, 5)

    def test_house_catalogue_is_local_not_standard(self):
        pool = shaped_local_pool(self.t, "OPS", 40, random.Random(1))
        col = Column("proc_code", LOCAL, None, pool * 10, True)
        self.assertEqual(discover("FP-GATED", col, self.t, 50, random.Random(0)).label, LOCAL)
        self.assertEqual(discover("PATTERN", col, self.t, 50, random.Random(0)).label, "OPS")

    def test_name_prior(self):
        self.assertEqual(name_prior("diag_icd_who"), "ICD10WHO")
        self.assertEqual(name_prior("COL_17"), None)
        self.assertEqual(discover("NAME", Column("COL_17", "ATC", 0, ["A10BA02"]), self.t, 5,
                                  random.Random(0)).label, NONE)


class Drift(unittest.TestCase):
    def test_code_swap_and_rename(self):
        t = build(0)
        r = random.Random(0)
        for ev, det in (("CODE_SWAP", "RESOLUTION"), ("SCHEMA_RENAME", "SCHEMA-HASH")):
            _, _, b = drift.stream(t, ev, 10, r)
            al = drift.monitor(t, b, r)
            self.assertTrue(al[det][10] and al["FINGERPRINT"][10], ev)
            self.assertFalse(any(al["SCHEMA-HASH"][:10]))


class Extraction(unittest.TestCase):
    def test_anchoring_gates(self):
        res = extraction.run(0, coverage=1.0)
        self.assertEqual(res["P0"]["anchored"], 0.0)
        self.assertGreater(res["P0"]["nodes_per_concept"], 1.5)
        self.assertGreater(res["P3"]["precision"], res["P2"]["precision"])
        self.assertGreater(res["P4"]["precision"], res["P3"]["precision"])
        self.assertLess(res["P5"]["review"], res["P4"]["review"])
        self.assertEqual(res["queue"]["genuine"], 0)  # full lexicon: only hallucinations are unlinked

    def test_no_errors_full_lexicon_is_exact(self):
        rates = {k: 0.0 for k in extraction.DEFAULT_RATES}
        res = extraction.run(1, coverage=1.0, rates=rates)
        self.assertEqual(res["P3"]["precision"], 1.0)
        self.assertEqual(res["P3"]["recall"], 1.0)


if __name__ == "__main__":
    unittest.main()
