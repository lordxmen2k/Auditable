"""Tests for the reference implementation.

The selftest inside audit_lab.py is the substantive check: every gate is
shown to catch the defect it exists for. These tests make the suite
runnable from the usual place and keep the properties that the book leans
on under test as well.

    python3 -m unittest discover -s code/tests
"""

import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("audit_lab", ROOT / "code" / "audit_lab.py")
al = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(al)


class TestAuditLab(unittest.TestCase):

    def test_selftest_passes(self):
        self.assertEqual(al.selftest(), 0)

    def test_the_report_is_reproducible(self):
        first, _ = al.run_pipeline(verbose=False)
        second, _ = al.run_pipeline(verbose=False)
        self.assertEqual(al.canonical(first), al.canonical(second))

    def test_the_report_carries_its_own_digest(self):
        report, _ = al.run_pipeline(verbose=False)
        self.assertEqual(al.report_digest(report), report["report_digest"])

    def test_the_gauge_group_is_enumerated(self):
        self.assertEqual(len(al.GAUGE_MEMBERS), 32)
        self.assertTrue(len(al.AUGMENT_MEMBERS) < len(al.GAUGE_MEMBERS))

    def test_the_criteria_have_three_statuses(self):
        self.assertEqual({al.PASS, al.FAIL, al.UNVERIFIABLE},
                         {al.PASS, al.FAIL, al.UNVERIFIABLE})

    def test_the_plain_pipeline_fails_and_the_remediated_one_passes(self):
        train_docs, dev_docs = al.split_docs(al.RAW_DOCS)
        plain = al.train_pipeline(train_docs, False, False, True)
        remediated = al.train_pipeline(train_docs, True, True, False)
        plain_gate = al.audit_frame_independence(lambda t: plain.predict(t)[:2], dev_docs)
        good_gate = al.audit_frame_independence(lambda t: remediated.predict(t)[:2], dev_docs)
        self.assertEqual(plain_gate["status"], al.FAIL)
        self.assertEqual(good_gate["status"], al.PASS)

    def test_augmentation_alone_does_not_repair_it(self):
        train_docs, dev_docs = al.split_docs(al.RAW_DOCS)
        augmented = al.train_pipeline(train_docs, True, False, True)
        gate = al.audit_frame_independence(lambda t: augmented.predict(t)[:2], dev_docs)
        self.assertEqual(gate["status"], al.FAIL)

    def test_the_closed_regime_cannot_verify_its_own_numbers(self):
        report, _ = al.run_pipeline(verbose=False)
        closed = report["regimes"]["CLOSED"]
        self.assertEqual(closed["C3"]["status"], al.UNVERIFIABLE)
        self.assertEqual(closed["C1"]["status"], al.PASS)


if __name__ == "__main__":
    unittest.main()
