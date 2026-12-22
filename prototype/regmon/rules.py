# -*- coding: utf-8 -*-
"""Deterministic impact rules (rules-first; an LLM is optional, see summarize.py).

Every announcement is classified from its title (+ snippet when present):
  * score 0      -> ignored (no material obligation / product / enforcement signal)
  * score 1-2    -> Low     (awareness only)
  * score 3-5    -> Medium  (relevant to advice or compliance; read)
  * score 6+     -> High    (changes what GUM or clients must do; act)

Each signal group counts once per item, except "high stakes" where every
distinct term adds 4 points (capped at 8) because two independent high-stakes
terms mean a stronger signal (e.g. full portability + commencement date).

The rule set is versioned (RULES_VERSION) and every item stores the version
and the matched signals, so a reviewer can re-run and audit any label.
"""
from __future__ import annotations

import re

RULES_VERSION = "rules-2026.12.22-v0.2.0"

# group -> (weight, cap, [(term, label), ...])
GROUPS: dict[str, tuple[int, int, list[tuple[str, str]]]] = {
    "rule": (3, 3, [
        ("consultation", "consultation / rule change"),
        ("code", "code or regime change"),
        ("regime", "code or regime change"),
        ("guideline", "guideline / guidance"),
        ("guidance", "guideline / guidance"),
        ("requirement", "new requirement"),
        ("requirements", "new requirement"),
        ("framework", "new framework"),
        ("circular", "regulatory circular"),
        ("standard", "standard / rule change"),
        ("rules", "standard / rule change"),
        ("measure", "new regulatory measure"),
    ]),
    "high": (4, 8, [
        ("fee", "fees or levy change"),
        ("levy", "fees or levy change"),
        ("portability", "MPF full portability"),
        ("early withdrawal", "MPF early withdrawal rules"),
        ("statutory audit", "statutory audit obligation"),
        ("court ruling", "court ruling / legal precedent"),
        ("enhanced measures", "enhanced compliance measures"),
    ]),
    "conduct": (2, 2, [
        ("safeguarding", "client asset safeguarding"),
        ("client assets", "client asset safeguarding"),
        ("client information", "client data / breach handling"),
        ("data breach", "client data / breach handling"),
        ("data security", "client data / breach handling"),
        ("cybersecurity", "cybersecurity"),
        ("cyber", "cybersecurity"),
        ("suspicious", "transaction monitoring"),
        ("monitoring", "transaction monitoring"),
        ("incident", "incident reporting"),
        ("conduct", "market conduct guidance"),
        ("anti-money laundering", "AML/CFT controls"),
        ("aml", "AML/CFT controls"),
        ("counter-financing", "AML/CFT controls"),
        ("aml/cft", "AML/CFT controls"),
        ("資料安全", "data security incident (Macau)"),
        ("安全事故", "data security incident (Macau)"),
        ("網絡安全", "cybersecurity (Macau)"),
        ("操守", "market conduct (Macau)"),
    ]),
    "enforce": (2, 2, [
        ("disciplined", "enforcement action"),
        ("bans", "enforcement action"),
        ("ban ", "enforcement action"),
        ("inspection", "inspection findings"),
        ("enforcement", "enforcement action"),
        ("fine", "fine / penalty"),
    ]),
    "scam": (1, 1, [
        ("scam", "scam warning"),
        ("fraud", "scam warning"),
        ("phishing", "scam warning"),
        ("phishing", "scam warning"),
        ("警惕", "scam warning (Macau)"),
        ("慎防", "scam warning (Macau)"),
        ("詐騙", "scam warning (Macau)"),
        ("warn", "public warning"),
        ("alert", "public warning"),
    ]),
    "timeline": (2, 2, [
        ("commence", "commencement date"),
        ("in force", "effective date"),
        ("effective", "effective date"),
        ("deadline", "deadline"),
        ("21 december", "commencement date"),
    ]),
}

# Items we never alert on, whatever the source (events, people, statistics,
# blogs).  This is the "what can be ignored" list from the PRD.
NOISE = [
    "forum", "conference", "seminar", "workshop", "symposium", "summit",
    "speech", "keynote", "ceremony", "awards", "expo", "fintech week",
    "roundtable", "annual report", "statistical digest", "statistics",
    "statistical", "provisional data", "provisional statistics", "latest data",
    "survey", "chairman's blog", "blog", "appointment", "appointed",
    "welcomes appointment", "elected", "election", "hosts", "attends",
    "participates", "visits", "delegation", "study visit",
    "就職", "組織架構", "出席", "會員大會", "年會", "研討會", "論壇", "維護",
    "統計", "年報", "演講", "致辭", "委任", "到訪",
]

# Virtual-asset-only SFC items are outside GUM's business lines.
VA_ONLY = ("virtual asset", "virtual assets", "stablecoin", "tokenis")

# A circular about IT plumbing (portal migration etc.) is awareness-only.
OPS_CIRCULAR = ("migration", "access management", "portal", "system upgrade")

# Business-line keyword map (first matching rule wins per source)
LINE_MPF, LINE_ORSO = "MPF", "ORSO"
LINE_INS = "Insurance & benefits"
LINE_MACAU = "Macau"

LINE_WHY = {
    LINE_MPF: "MPF rules, schemes or member services — affects MPF consultants and member communications.",
    LINE_ORSO: "ORSO schemes and voluntary contributions — affects employer clients and scheme administration.",
    LINE_INS: "Group insurance and employee benefits — affects benefits advice and GUM compliance.",
    LINE_MACAU: "Macau insurance and pension rules — relevant to clients with Macau staff.",
}

_SRC_LINE = {"MPFA": LINE_MPF, "IA": LINE_INS, "SFC": LINE_MPF, "AMCM": LINE_MACAU}


def business_lines(source: str, text: str) -> list[str]:
    t = text.lower()
    if source == "MPFA":
        if "orso" in t or "occupational retirement" in t:
            return [LINE_ORSO]
        return [LINE_MPF]
    if source == "SFC":
        if _is_va_only(source, text):
            return []
        return [LINE_MPF]
    return [_SRC_LINE.get(source, LINE_MPF)]


def _is_va_only(source: str, text: str) -> bool:
    """SFC items about virtual assets only. A circular addressed to
    'intermediaries' or 'licensed corporations' generally still covers
    MPF-related licensed intermediaries."""
    t = text.lower()
    if source != "SFC" or not any(k in t for k in VA_ONLY):
        return False
    generic = ("circular to intermediaries" in t) or ("circular to licensed corporations" in t)
    return not generic


def _matched(term: str, text_l: str) -> bool:
    """Plain substring for Chinese terms; ASCII terms get a word boundary plus
    common English suffixes so 'scam' also matches 'scams', 'ban' -> 'bans'."""
    if re.match(r"^[a-z0-9 ]+$", term):
        stem = re.escape(term.strip())
        return re.search(r"(?<![a-z])" + stem + r"(?:s|es|ed|d|ing)?(?![a-z])", text_l) is not None
    return term in text_l


def classify(source: str, title: str, snippet: str = "", category: str = "") -> dict:
    """Return relevance/impact/lines/signals/reason for one item.

    The classifier reads the **title only** (every regulator headline states
    its subject; snippets are shown to the human but do not change the label,
    which keeps the decision auditable from the headline alone)."""
    text = title
    tl = text.lower().strip()

    if _is_va_only(source, text):
        return {"relevance": "ignored", "impact": None, "score": 0, "signals": [],
                "business_lines": [],
                "reason": "Ignored: virtual-asset-only item — outside GUM's MPF/ORSO/benefits (HK) and Macau lines."}

    noise_hit = next((n for n in NOISE if _matched(n, tl)), None)
    score = 0
    labels: list[str] = []
    for group, (weight, cap, terms) in GROUPS.items():
        got = 0
        for term, label in terms:
            if _matched(term, tl):
                got += weight
                if label not in labels:
                    labels.append(label)
        if got:
            score += min(got, cap)

    if noise_hit and score < 6:
        # Events, appointments, statistics and blogs are ignored unless the
        # text also carries an unmistakable high-stakes regulatory signal.
        return {"relevance": "ignored", "impact": None, "score": 0, "signals": [],
                "business_lines": [], "reason": "Ignored: routine (event / personnel / statistics / blog).",
                "noise_hit": noise_hit}

    if score == 0:
        return {"relevance": "ignored", "impact": None, "score": 0, "signals": [],
                "business_lines": business_lines(source, text),
                "reason": "Ignored: no obligation, product or enforcement signal in the title."}

    if any(t in tl for t in OPS_CIRCULAR):
        score = min(score, 2)  # IT / operational housekeeping notice

    lines = business_lines(source, text)
    if score >= 6:
        impact = "High"
        reason = "High — " + "; ".join(labels[:3])
    elif score >= 3:
        impact = "Medium"
        reason = "Medium — " + "; ".join(labels[:3])
    else:
        impact = "Low"
        reason = "Low — " + "; ".join(labels[:3])
    return {"relevance": "relevant", "impact": impact, "score": min(score, 10),
            "signals": labels, "business_lines": lines, "reason": reason}
