import contextlib
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from fractions import Fraction

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/ntn-paper-evidence/scripts"))
import check_evidence as ce


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.p = Path(temp.name)
        for name in ("claims.json", "receipts.csv", "manuscript.tex"):
            shutil.copyfile(ROOT / "examples" / name, self.p / name)
        self.manifest = self.p / "claims.json"
        self.cfg = json.loads(self.manifest.read_text("utf-8"))

    def run_rows(self):
        self.manifest.write_text(json.dumps(self.cfg), "utf-8")
        return ce.audit(self.manifest)["rows"]

    def test_worked_example(self):
        rows = self.run_rows()
        self.assertEqual([r["status"] for r in rows], ["MATCH","CONTRADICTED","SCOPE_MISMATCH","SCOPE_MISMATCH","MATCH","UNRESOLVED"])
        self.assertEqual(rows[1]["exact"], "9/2")
        self.assertEqual(rows[1]["csv_lines"], [6,7,8,9])
        self.assertEqual(rows[1]["samples"], rows[4]["samples"])
        self.assertEqual(rows[3]["observed"]["kind"], "simulation")

    def test_report_is_reproducible(self):
        r = ce.audit(self.manifest)
        self.assertEqual((ce.markdown(r) + "\n"), (ROOT / "examples/ledger.md").read_text("utf-8"))

    def test_exact_rounding(self):
        self.assertEqual(ce.display(Fraction("2.345"), 2), "2.35")
        self.assertEqual(ce.display(Fraction("-2.345"), 2), "-2.35")
        self.assertEqual(ce.display(Fraction(-1,1000), 2), "0.00")

    def test_denominator_mismatch(self):
        self.cfg["claims"][0]["n"] = 40
        self.assertEqual(self.run_rows()[0]["status"], "SCOPE_MISMATCH")

    def test_unit_mismatch(self):
        self.cfg["claims"][4]["unit"] = "kbit/s"
        self.assertEqual(self.run_rows()[4]["status"], "SCOPE_MISMATCH")

    def test_not_an_exact_numeral(self):
        self.cfg["claims"][3]["stated"] = "2"
        self.assertEqual(self.run_rows()[3]["status"], "UNRESOLVED")

    def test_comment_is_not_a_second_claim(self):
        p = self.p / "manuscript.tex"
        quote = self.cfg["claims"][0]["quote"]
        with p.open("a", encoding="utf-8") as f: f.write("\n% " + quote)
        self.assertEqual(self.run_rows()[0]["status"], "MATCH")

    def test_ambiguous_quote(self):
        with (self.p/"manuscript.tex").open("a",encoding="utf-8") as f: f.write("\n"+self.cfg["claims"][0]["quote"])
        self.assertEqual(self.run_rows()[0]["status"], "UNRESOLVED")

    def test_duplicate_sample(self):
        with (self.p/"receipts.csv").open("a", encoding="utf-8") as f:
            f.write("service,p01,four-test-passes,simulation,all_streams_met,boolean,1\n")
        with self.assertRaisesRegex(ValueError, "duplicate series/sample"): self.run_rows()

    def test_mixed_population(self):
        p = self.p/"receipts.csv"
        p.write_text(p.read_text("utf-8").replace("p02,four-test-passes","p02,elsewhere",1), "utf-8")
        with self.assertRaisesRegex(ValueError,"mixed metadata"): self.run_rows()

    def test_duplicate_claim_id(self):
        self.cfg["claims"][4]["id"] = self.cfg["claims"][0]["id"]
        with self.assertRaisesRegex(ValueError,"duplicate claim id"): self.run_rows()

    def test_nonbinary_count(self):
        p = self.p/"receipts.csv"
        p.write_text(p.read_text("utf-8").replace("boolean,1","boolean,2",1), "utf-8")
        with self.assertRaisesRegex(ValueError,"Boolean"): self.run_rows()

    def test_missing_series_does_not_become_zero(self):
        self.cfg["claims"][0]["series"] = "absent"
        r = self.run_rows()[0]
        self.assertEqual((r["status"],r["computed"]), ("UNRESOLVED",None))

    def test_cli_exit_codes(self):
        def call():
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                return ce.main([str(self.manifest), "--format", "json"])
        self.assertEqual(call(), 1)
        self.cfg["claims"] = self.cfg["claims"][:1]
        self.run_rows()
        self.assertEqual(call(), 0)
        self.manifest.write_text("{}", "utf-8")
        self.assertEqual(call(), 2)

    def test_receipt_outside_root(self):
        self.cfg["receipts"] = "../outside.csv"
        with self.assertRaisesRegex(ValueError,"outside"): self.run_rows()


if __name__ == "__main__":
    unittest.main()
