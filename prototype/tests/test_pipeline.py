#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Smoke tests for the Regulatory Update Monitor (standard library unittest).

    python tests/test_pipeline.py
"""
from __future__ import annotations

import datetime as dt
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from regmon import pipeline, rules  # noqa: E402
from regmon.summarize import has_cjk, summarize  # noqa: E402


class RulesTest(unittest.TestCase):
    def test_high_rule_termination(self):
        c = rules.classify("MPFA", "Enhanced measures to protect MPF scheme members Combat false early withdrawal of MPF")
        self.assertEqual(c["impact"], "High")
        self.assertIn("MPF", c["business_lines"])

    def test_high_consultation_fee(self):
        c = rules.classify("IA", "Insurance Authority launches public consultation on review of annual fees and premium levy")
        self.assertEqual(c["impact"], "High")
        self.assertIn("Insurance & benefits", c["business_lines"])

    def test_routine_is_ignored(self):
        c = rules.classify("IA", "Insurance Authority publishes its Annual Report 2025-26")
        self.assertEqual(c["relevance"], "ignored")
        self.assertIsNone(c["impact"])

    def test_va_only_ignored_but_intermediary_circular_kept(self):
        va = rules.classify("SFC", "Circular to licensed virtual asset service providers, associated entities and licensed corporations providing virtual asset dealing services")
        self.assertEqual(va["relevance"], "ignored")
        inter = rules.classify("SFC", "Circular to intermediaries, SFC-licensed virtual asset service providers and associated entities – Reporting and notification of cybersecurity incidents")
        self.assertIsNotNone(inter["impact"])

    def test_plural_terms_match(self):
        c = rules.classify("MPFA", "HKMA, SFC, IA and MPFA urge public to guard against scams and frauds following data breaches")
        self.assertEqual(c["impact"], "Medium")

    def test_orso_line(self):
        c = rules.classify("MPFA", "MPFA reminds occupational retirement scheme administrators and employers of importance in complying with statutory audit obligations")
        self.assertEqual(c["business_lines"], ["ORSO"])
        self.assertEqual(c["impact"], "Medium")

    def test_macau_lines(self):
        c = rules.classify("AMCM", "兩家保險公司涉資料安全事故 金管局籲市民慎防詐騙")
        self.assertEqual(c["business_lines"], ["Macau"])
        self.assertEqual(c["impact"], "Medium")

    def test_summary_has_gloss_for_chinese(self):
        title = "慎防涉及手機近場通訊（NFC）功能的詐騙"
        c = rules.classify("AMCM", title)
        s = summarize({"source": "AMCM", "title": title}, c)
        self.assertTrue(has_cjk(title))
        self.assertIn("NFC", s["gloss"])
        self.assertEqual(s["summary_method"], "glossary (zh->en term map)")


class PipelineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = pipeline.build(as_of=dt.date(2026, 12, 22), days=90, offline=True)
        cls.stats = cls.res["stats"]

    def test_window_counts(self):
        st = self.stats
        self.assertEqual(st["in_window_total"], 62)
        self.assertEqual(st["unique_in_window"], 61)
        self.assertEqual(st["duplicates"], 1)
        self.assertEqual(st["counts"], {"High": 3, "Medium": 12, "Low": 8, "Ignore": 38})

    def test_all_sources_healthy_in_snapshot(self):
        for name, h in self.stats["source_health"].items():
            self.assertEqual(h["status"], "ok", name)
        self.assertEqual(set(self.stats["source_health"]), {"MPFA", "SFC", "IA", "AMCM"})

    def test_items_carry_audit_fields(self):
        for r in self.res["items"]:
            self.assertEqual(r["rules_version"], rules.RULES_VERSION)
            self.assertTrue(r["run_at"])
            self.assertIn("summary", r)
            self.assertIn("impact_reason", r)

    def test_duplicate_keeps_mpfa_primary(self):
        dup = [r for r in self.res["items"] if r.get("duplicate_of")]
        self.assertEqual(len(dup), 1)
        self.assertEqual(dup[0]["source"], "IA")
        prim = next(r for r in self.res["items"] if r["id"] == dup[0]["duplicate_of"])
        self.assertEqual(prim["source"], "MPFA")
        self.assertIn("IA", prim.get("also_sources", []))


if __name__ == "__main__":
    unittest.main(verbosity=2)
