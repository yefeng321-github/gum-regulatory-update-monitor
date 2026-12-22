# -*- coding: utf-8 -*-
"""Build data/gold.csv: the hand-labelled 90-day gold set used by backtest.py."""
import csv, datetime as dt, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
snap = json.loads((ROOT / "data" / "snapshot.json").read_text(encoding="utf-8"))
start, end = dt.date(2026, 9, 23), dt.date(2026, 12, 22)

rows = []
for s, d in snap["sources"].items():
    for x in d["items"]:
        dd = dt.date.fromisoformat(x["date"])
        if start <= dd <= end:
            rows.append(x)
rows.sort(key=lambda x: (x["date"], x["source"]))

# (source, date, title-prefix) -> (impact, line(s), note)
G = {
 ("SFC","2026-12-21","Circular to licensed corporations – Safeguarding"):("Medium","MPF","SFC cyber/transaction-monitoring guidance to licensed corporations (incl. fund managers)."),
 ("SFC","2026-12-21","Circular to licensed virtual asset service providers"):("Ignore","","VA-only circular; outside GUM business lines."),
 ("SFC","2026-12-21","Circular to intermediaries, SFC-licensed virtual asset"):("Medium","MPF","Cyber incident reporting applies to intermediaries incl. MPF fund managers."),
 ("SFC","2026-12-21","SFC issues comprehensive guidance to strengthen cybersecurity"):("Medium","MPF","Cybersecurity guidance to financial industry — review with MPF fund managers."),
 ("MPFA","2026-12-21","MPFA Chairman welcomes appointment"):("Ignore","","Personnel appointment."),
 ("SFC","2026-12-18","SFC welcomes Process Review Panel"):("Ignore","","Governance report; no GUM obligation."),
 ("SFC","2026-12-18","New speech by Elisa Ng"):("Ignore","","Speech."),
 ("SFC","2026-12-17","SFC shares latest data"):("Ignore","","Statistics."),
 ("AMCM","2026-12-17","慎防涉及手機近場通訊"):("Low","Macau","General scam warning (NFC) — awareness only."),
 ("SFC","2026-12-15","Circular to licensed corporations, SFC-licensed virtual asset"):("Medium","MPF","Client information / data breach handling — relevant to trustees & fund managers."),
 ("SFC","2026-12-15","SFC bans Pun Ko Fung"):("Low","MPF","Individual enforcement action — awareness."),
 ("SFC","2026-12-11","Circular to intermediaries Infrastructure migration"):("Low","MPF","HKEX access portal migration — IT housekeeping."),
 ("AMCM","2026-12-11","澳門金管局赴聖多美和普林西比"):("Ignore","","Event / conference."),
 ("AMCM","2026-12-11","\"過數易\"下週一新增人民幣服務"):("Ignore","","Macau payment system; not pension/insurance."),
 ("AMCM","2026-12-11","\"跨境支付通\"下週一推出"):("Ignore","","Macau payment system; not pension/insurance."),
 ("AMCM","2026-12-11","中國人民銀行、澳門金融管理局聯合公告"):("Ignore","","Joint payment-system announcement; outside pension/insurance."),
 ("AMCM","2026-12-11","金管局籲居民提高警覺防詐騙"):("Low","Macau","General scam warning — awareness."),
 ("SFC","2026-12-10","New speech by Kelvin Wong"):("Ignore","","Speech."),
 ("MPFA","2026-12-10","About 100 pension supervisors"):("Ignore","","Event / workshop."),
 ("SFC","2026-12-09","SFC bans Xu Tao"):("Low","MPF","Individual enforcement action — awareness."),
 ("MPFA","2026-12-09","MPFA Executive Director (Policy) elected"):("Ignore","","Personnel."),
 ("IA","2026-12-09","Insurance Authority publishes its Annual Report"):("Ignore","","Annual report."),
 ("MPFA","2026-12-08","2026 Global Forum on Private Pensions Opens"):("Ignore","","Event."),
 ("IA","2026-12-08","Insurance Authority publishes report of a thematic study on mental health"):("Low","Insurance & benefits","Thematic study — product/market insight, no obligation."),
 ("MPFA","2026-12-06","MPFA Chairman's Blog"):("Ignore","","Blog."),
 ("MPFA","2026-12-03","MPFA welcomes court ruling on unregistered MPF marketing"):("Medium","MPF","Court precedent on unregistered MPF marketing — compliance watch."),
 ("MPFA","2026-12-02","HKMA, SFC, IA and MPFA urge public"):("Medium","MPF; Insurance & benefits","Joint scam warning after data breaches — client communication."),
 ("IA","2026-12-02","HKMA, SFC, IA and MPFA urge public"):("Medium","MPF; Insurance & benefits","Duplicate of MPFA item."),
 ("AMCM","2026-11-29","兩家保險公司涉資料安全事故"):("Medium","Macau; Insurance & benefits","Insurer data security incident + scam warning — Macau clients."),
 ("MPFA","2026-11-25","Phase One MPF Full Portability"):("High","MPF","Phase One MPF Full Portability commences 21 Dec — client advice & ops."),
 ("MPFA","2026-11-23","MPFA Releases the September 2026 Issue"):("Ignore","","Statistical digest."),
 ("IA","2026-11-20","Annual statistics of Hong Kong insurance industry"):("Ignore","","Statistics."),
 ("AMCM","2026-11-18","【施政回顧】"):("Ignore","","Policy review recap (Macau)."),
 ("IA","2026-11-16","Insurance Authority grants new authorization"):("Low","Insurance & benefits","New insurer authorization — low relevance to GUM clients."),
 ("IA","2026-11-13","Asian Insurance Forum 2026 concludes"):("Ignore","","Event."),
 ("IA","2026-11-12","Insurance Authority hosts IAIS Annual Conference"):("Ignore","","Event."),
 ("AMCM","2026-11-12","\"快速支付系統\"週六進行維護"):("Ignore","","Payment system maintenance."),
 ("IA","2026-11-11","Insurance Authority bans Lim Ka Kit"):("Low","Insurance & benefits","Individual ban (joint enforcement) — compliance awareness."),
 ("SFC","2026-11-06","SFC concludes consultation on further restricting"):("Medium","MPF","Consultation conclusion: misleading names by unregulated entities."),
 ("IA","2026-11-04","Insurance Authority launches public consultation on review of annual fees"):("High","Insurance & benefits","Public consultation on annual fees & premium levy — affects cost structure."),
 ("IA","2026-11-02","Insurance Authority highlights AI strategy"):("Ignore","","Event speech (FinTech Week)."),
 ("MPFA","2026-10-27","MPFA reminds occupational retirement scheme"):("Medium","ORSO","Statutory audit obligations reminder for ORSO employers/administrators."),
 ("MPFA","2026-10-25","MPFA Chairman's Blog - A New Chapter"):("Ignore","","Blog."),
 ("IA","2026-10-23","Insurance Authority releases provisional statistics"):("Ignore","","Statistics."),
 ("AMCM","2026-10-22","金管局行政管理委員會主席"):("Ignore","","Personnel."),
 ("AMCM","2026-10-22","金管局今（22）日過渡至新組織架構"):("Ignore","","Organisational change (Macau)."),
 ("AMCM","2026-10-21","金管局出席2026年國際貨幣基金組織"):("Ignore","","Event / meeting."),
 ("AMCM","2026-10-21","金管局提醒市民警惕偽冒金融機構信息"):("Low","Macau","Fake-financial-institution scam alert — awareness."),
 ("AMCM","2026-10-16","金管局聯同銀行公會到訪巴西"):("Ignore","","Visit / promotion."),
 ("IA","2026-10-14","Insurance intermediaries disciplined for breaching anti-money laundering"):("Medium","Insurance & benefits","AML/CFT disciplinary action against intermediaries — compliance relevance."),
 ("MPFA","2026-10-13","MPFA and eMPF Company Chairman encourages employers"):("Ignore","","Speech / encouragement."),
 ("SFC","2026-10-12","SFC proceeds to strengthen targeted tools"):("Low","MPF","Corporate misconduct tools — low relevance to MPF."),
 ("SFC","2026-10-08","Joint Statement on Financial Statements"):("Low","MPF","Going-concern joint statement — audit angle; low."),
 ("SFC","2026-10-07","SFC to proceed with enhancements to Hong Kong's retail fund regime code"):("Medium","MPF","Retail fund regime code enhancements — relevant to MPF fund range."),
 ("MPFA","2026-10-06","MPFA releases provisional data on MPF investment returns"):("Ignore","","Statistics."),
 ("AMCM","2026-10-05","金管局舉辦網絡安全事故研討會"):("Ignore","","Event / workshop."),
 ("MPFA","2026-10-04","MPFA Chairman's Blog - eMPF"):("Ignore","","Blog."),
 ("IA","2026-09-30","Latest edition of Conduct In Focus"):("Low","Insurance & benefits","Conduct newsletter (social media trends) — awareness."),
 ("AMCM","2026-09-30","IMF第四條款磋商報告"):("Ignore","","IMF report (Macau macro)."),
 ("AMCM","2026-09-30","澳門機構首次透過mBridge"):("Ignore","","Capital markets infrastructure."),
 ("MPFA","2026-09-28","Enhanced measures to protect MPF scheme members"):("High","MPF","Enhanced measures against false early withdrawal of MPF — client-facing change."),
 ("IA","2026-09-24","Insurance Authority inspection results"):("Medium","Insurance & benefits","IA inspection findings + AML/CFT fine — compliance relevance."),
}

norm = lambda s: s.replace("\u2019", "'").replace("\u2018", "'")
out, missing = [], []
for x in rows:
    key = next((k for k in G if k[0] == x["source"] and k[1] == x["date"]
                and norm(x["title"]).startswith(k[2])), None)
    if not key:
        missing.append(x); continue
    imp, line, note = G[key]
    out.append({"date": x["date"], "source": x["source"], "category": x["category"],
                "title": x["title"], "gold_impact": imp, "gold_line": line,
                "gold_note": note, "url": x["url"]})

print("rows", len(rows), "mapped", len(out), "missing", len(missing))
for m in missing:
    print("  MISS", m["source"], m["date"], m["title"][:90])
from collections import Counter
print(Counter(r["gold_impact"] for r in out))
path = ROOT / "data" / "gold.csv"
with path.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["date", "source", "category", "title", "gold_impact",
                                      "gold_line", "gold_note", "url"])
    w.writeheader(); w.writerows(out)
print("wrote", path)
