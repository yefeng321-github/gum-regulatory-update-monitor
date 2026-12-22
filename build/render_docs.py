# -*- coding: utf-8 -*-
"""Render the HTML documents to PDF/PNG with Playwright Chromium.

    python build/render_docs.py
"""
from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SUB = ROOT / "submission"


def main() -> int:
    SUB.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        # ---- PRD -----------------------------------------------------------------
        page = browser.new_page()
        page.goto((DOCS / "prd.html").as_uri(), wait_until="load")
        page.pdf(path=str(SUB / "01_PRD_Regulatory_Update_Monitor.pdf"), format="A4",
                 print_background=True,
                 margin={"top": "12mm", "bottom": "13mm", "left": "11mm", "right": "11mm"},
                 display_header_footer=True,
                 header_template="<div></div>",
                 footer_template="<div style='width:100%;text-align:center;font-size:7pt;color:#6b7280;'>"
                                 "GUM Regulatory Update Monitor — PRD — Wu Shaobin — page <span class='pageNumber'></span> of <span class='totalPages'></span></div>")
        page.close()

        # ---- Flowcharts ------------------------------------------------------------
        flow = browser.new_page(viewport={"width": 1180, "height": 1560}, device_scale_factor=2)
        flow.goto((DOCS / "flowcharts.html").as_uri(), wait_until="load")
        flow.wait_for_timeout(300)
        flow.screenshot(path=str(SUB / "02_Flowcharts_AsIs_vs_ToBe.png"), full_page=True)
        flow.pdf(path=str(SUB / "02_Flowcharts_AsIs_vs_ToBe.pdf"), format="A4", landscape=True,
                 print_background=True, margin={"top": "8mm", "bottom": "8mm", "left": "8mm", "right": "8mm"},
                 display_header_footer=True, header_template="<div></div>",
                 footer_template="<div style='width:100%;text-align:center;font-size:7pt;color:#6b7280;'>"
                                 "GUM Regulatory Update Monitor — Current vs Proposed process — Wu Shaobin</div>")
        flow.close()
        browser.close()
    print("rendered:", SUB / "01_PRD_Regulatory_Update_Monitor.pdf", "|", SUB / "02_Flowcharts_AsIs_vs_ToBe.pdf",
          "|", SUB / "02_Flowcharts_AsIs_vs_ToBe.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
