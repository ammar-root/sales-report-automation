"""Daily sales report automation.

Reads an orders CSV (order_id,date,product,qty,unit_price,status), cleans it
(drops duplicates and cancelled orders, fixes bad numbers), and writes a
Markdown report plus a cleaned CSV. Optionally posts the summary to a webhook
(Telegram, Slack, n8n) when REPORT_WEBHOOK is set.

Usage: python report.py orders.csv outdir/
"""
import csv
import json
import os
import sys
import urllib.request
from collections import defaultdict


def clean(rows):
    seen, out, dropped = set(), [], 0
    for r in rows:
        oid = (r.get("order_id") or "").strip()
        if not oid or oid in seen or (r.get("status") or "").strip().lower() == "cancelled":
            dropped += 1
            continue
        try:
            qty = int(float(r["qty"]))
            price = float(r["unit_price"])
        except (KeyError, ValueError):
            dropped += 1
            continue
        if qty <= 0 or price < 0:
            dropped += 1
            continue
        seen.add(oid)
        out.append({"order_id": oid, "date": r["date"].strip(), "product": r["product"].strip().title(),
                    "qty": qty, "unit_price": price, "total": round(qty * price, 2)})
    return out, dropped


def summarize(rows):
    by_product, by_day = defaultdict(float), defaultdict(float)
    for r in rows:
        by_product[r["product"]] += r["total"]
        by_day[r["date"]] += r["total"]
    return {"orders": len(rows), "revenue": round(sum(r["total"] for r in rows), 2),
            "top_products": sorted(by_product.items(), key=lambda x: -x[1])[:3],
            "by_day": dict(sorted(by_day.items()))}


def markdown(s, dropped):
    lines = ["# Sales report", "", f"- Orders: {s['orders']}", f"- Revenue: {s['revenue']}",
             f"- Rows dropped while cleaning: {dropped}", "", "## Top products"]
    lines += [f"{i}. {p}: {v:.2f}" for i, (p, v) in enumerate(s["top_products"], 1)]
    lines += ["", "## By day"] + [f"- {d}: {v:.2f}" for d, v in s["by_day"].items()]
    return "\n".join(lines) + "\n"


def main(src, outdir):
    os.makedirs(outdir, exist_ok=True)
    rows, dropped = clean(list(csv.DictReader(open(src, newline="", encoding="utf-8"))))
    s = summarize(rows)
    with open(os.path.join(outdir, "clean_orders.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["order_id"])
        w.writeheader(); w.writerows(rows)
    md = markdown(s, dropped)
    open(os.path.join(outdir, "report.md"), "w", encoding="utf-8").write(md)
    hook = os.environ.get("REPORT_WEBHOOK")
    if hook:
        req = urllib.request.Request(hook, json.dumps({"text": md}).encode(), {"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=15)
    return s, dropped


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__); sys.exit(1)
    print(main(*sys.argv[1:]))
