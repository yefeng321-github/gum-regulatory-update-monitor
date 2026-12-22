# -*- coding: utf-8 -*-
"""Plain-English summary layer.

Deterministic template summariser (rules-first): it adds what each
announcement *means* — impact sentence + business-line implication — and a
recommended action. Chinese-only AMCM titles are additionally glossed into
English through a small term glossary (the Authority publishes no English
title for those items).

An optional LLM hook can replace the template sentence when an API key is
configured; it is OFF by default so the prototype runs offline with the
standard library only. Whatever path is used, ``summary_method`` on each item
records which one produced the text.
"""
from __future__ import annotations

import re

from .rules import LINE_WHY

ACTION = {
    "High": "Review this week and brief affected clients.",
    "Medium": "Read before the next client conversation or team check-in.",
    "Low": "Awareness only — no action needed.",
}

IMPACT_SENTENCE = {
    "High": "Changes what GUM or our clients must do.",
    "Medium": "Relevant to GUM's advice or compliance obligations.",
    "Low": "Peripheral signal; useful for awareness.",
}

# --------------------------------------------------------------------------
# Chinese-title glossary (AMCM publishes some items in Chinese only).
# Ordered, first match wins; produces a plain-English one-sentence gloss.
# --------------------------------------------------------------------------
_ZH_RULES = [
    (("兩家保險公司", "資料安全事故"), "Two insurance companies are involved in data-security incidents; AMCM urges the public to guard against scams."),
    (("保險公司", "資料安全事故"), "An insurer is involved in a data-security incident; AMCM urges the public to guard against scams."),
    (("偽冒金融機構",), "AMCM reminds the public to beware of fake messages impersonating financial institutions."),
    (("手機近場通訊",), "AMCM warns the public about scams involving mobile NFC (near-field communication) features."),
    (("NFC", "詐騙"), "AMCM warns the public about scams involving mobile NFC (near-field communication) features."),
    (("詐騙",), "AMCM urges the public to stay alert to scams and fraud."),
    (("警惕",), "AMCM urges the public to stay alert to fraudulent messages."),
]

_ZH_TERMS = [
    ("金管局", "AMCM"), ("保險業", "insurance sector"), ("保險", "insurance"),
    ("強制車險", "compulsory motor insurance"), ("監管", "supervision"),
    ("旅客", "travel"), ("退休", "retirement"), ("養老", "pension"),
]

_CJK = re.compile(r"[\u4e00-\u9fff]")


def has_cjk(s: str) -> bool:
    return bool(_CJK.search(s or ""))


def zh_gloss(title: str) -> str:
    for terms, sentence in _ZH_RULES:
        if all(t in title for t in terms):
            return sentence
    bits = [en for zh, en in _ZH_TERMS if zh in title][:3]
    if bits:
        return "Chinese-language AMCM announcement covering: " + ", ".join(bits) + " (no official English title)."
    return "Chinese-language AMCM announcement (no official English title) — see source link."


def summarize(item: dict, cls: dict) -> dict:
    """Return summary text + implication + action + method for one classified item."""
    title = item.get("title", "")
    src = item.get("source", "")
    impact = cls.get("impact") or "Ignore"
    lines = cls.get("business_lines") or []
    why = " ".join(LINE_WHY[l] for l in lines if l in LINE_WHY)

    gloss = None
    if src == "AMCM" and has_cjk(title):
        gloss = zh_gloss(title)
        method = "glossary (zh->en term map)"
    else:
        method = "template (rules-first)"

    parts = []
    if gloss:
        parts.append(gloss)
    if impact in IMPACT_SENTENCE:
        parts.append(IMPACT_SENTENCE[impact])
    if why:
        parts.append(why)

    return {"summary": " ".join(parts).strip(), "gloss": gloss, "implication": why,
            "action": ACTION.get(impact, ""), "summary_method": method}
