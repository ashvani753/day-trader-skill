#!/usr/bin/env python3
"""Turn trader/watchlist.json (from scan.py daily) into a Markdown report."""
import json, os, sys, datetime

LABEL = {"breakout_20d": "20-day closing-high breakout", "bull_flag": "Bull flag",
         "reclaim_ma20": "Reclaimed 20-day average", "oversold": "Oversold (RSI < 30)",
         "oversold_bounce": "Oversold bounce"}
TOP = 15

def main(watch="trader/watchlist.json", universe="trader/universe.txt", out_dir="reports"):
    w = json.load(open(watch))
    names = {}
    if os.path.exists(universe):
        for line in open(universe):
            sym, _, name = line.rstrip("\n").partition("|")
            names[sym] = name
    hits = w.get("hits", [])
    as_of = w.get("as_of") or (hits[0]["close_date"] if hits else None) or "n/a"
    day = datetime.date.today().isoformat()
    L = ["# Daily setup scan: %s" % day, "",
         "Closes through **%s**. Scanned %s of %s symbols (%s failed), liquid filter: price >= $%s, volume >= %s." % (
             as_of, w.get("scanned"), w.get("universe"), w.get("failed"),
             w["filters"]["min_price"], format(int(w["filters"]["min_volume"]), ",")), "",
         "**%d charts matched a rule.**" % len(hits), ""]
    if w.get("universe") and not w.get("scanned"):
        L += ["> The scan fetched no data. Yahoo may be down or rate-limiting; check the workflow log.", ""]
    L += ["| Setup | Matches |", "| --- | --- |"]
    for k, lab in LABEL.items():
        L.append("| %s | %d |" % (lab, sum(1 for h in hits if k in h["setups"])))
    L.append("")
    for k, lab in LABEL.items():
        group = [h for h in hits if k in h["setups"]]
        if not group:
            continue
        L += ["## %s (%d)" % (lab, len(group)), "", "Most traded first, top %d." % min(TOP, len(group)), "",
              "| Symbol | Name | Close | RSI 14 | Volume |", "| --- | --- | --- | --- | --- |"]
        for h in group[:TOP]:
            L.append("| %s | %s | $%.2f | %.1f | %s |" % (h["symbol"], names.get(h["symbol"], "")[:40],
                     h["price"], h["rsi"], format(h["volume"] or 0, ",")))
        L.append("")
    L += ["---", "A scan is a list of charts that match a rule, not a list of stocks to buy. "
          "Free Yahoo data, can lag. Not financial advice."]
    md = "\n".join(L) + "\n"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, day + ".md")
    open(path, "w").write(md)
    print(path)

if __name__ == "__main__":
    main(*sys.argv[1:])
