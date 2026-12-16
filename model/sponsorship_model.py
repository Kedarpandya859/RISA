"""Sponsorship cash model behind slides 1 and 2.

Run:  python model/sponsorship_model.py
Prints the funnel (base and stretch), cash before the fest, each bet's
cash added, the scores used to rank the bets, and the sensitivity checks.
Writes model/model_output.json. No external packages needed.
"""
import json, pathlib

CASH_SHARE = 0.90      # 2025: Rs 20.0L of Rs 22.4L confirmed value was cash
PAID_EARLY = 0.90      # assumption, protected by Bet 1 pay-to-lock terms

# source: (brands, meet rate, proposal rate, sign rate, average deal in Rs lakh)
BASE = {
    "Renewals (2025 cash partners)": (20, .80, .90, .55, 1.00),
    "Warm intros":                   (36, .80, .85, .75, 0.92),
    "Inbound form":                  (22, .75, .85, .75, 0.95),
    "Anchor tier":                   (10, .40, .75, .25, 4.00),
    "Cold, targeted test":           (60, .18, .80, .20, 0.60),
}
STRETCH = {
    "Renewals (2025 cash partners)": (20, .90, .95, .60, 1.15),
    "Warm intros":                   (45, .85, .90, .75, 0.95),
    "Inbound form":                  (26, .80, .90, .75, 1.00),
    "Anchor tier":                   (15, .50, .80, .30, 5.00),
    "Cold, targeted test":           (70, .20, .85, .25, 0.60),
}
BETS = {  # id: (name, confidence, person-weeks, budget Rs)
    "B1": ("Deal SLA + pay-to-lock", 0.9, 2, 0),
    "B2": ("Renewals + results pack", 0.6, 4, 15000),
    "B3": ("Warm intro engine", 0.8, 6, 40000),
    "B4": ("Inbound page", 0.6, 4, 50000),
    "B5": ("Price tiers + anchor", 0.3, 5, 30000),
}

def row(b, m, p, w, a):
    meetings = b * m; proposals = meetings * p; deals = proposals * w
    return dict(brands=b, meetings=meetings, proposals=proposals, deals=deals, signed=deals * a)

def funnel(src):
    rows = {k: row(*v) for k, v in src.items()}
    tot = {f: sum(r[f] for r in rows.values()) for f in ["brands", "meetings", "proposals", "deals", "signed"]}
    tot["cash"] = tot["signed"] * CASH_SHARE * PAID_EARLY
    return rows, tot

def signed(b, m, p, w, a):
    return row(b, m, p, w, a)["signed"]

def main():
    K = CASH_SHARE * PAID_EARLY
    base_rows, base = funnel(BASE)
    st_rows, st = funnel(STRETCH)
    w, i = BASE["Warm intros"], BASE["Inbound form"]

    # Baseline (no new bets): 2025 volumes (27 intro brands, 17 inbound) at 2025
    # proposal rates (78%, 54%) and the cautious 2026 meet/sign rates.
    baseline = signed(27, w[1], .78, w[3], w[4]) + signed(17, i[1], .54, i[3], i[4])
    b1 = signed(27, *w[1:]) + signed(17, *i[1:]) - baseline           # proposal rate -> 85%
    b3 = signed(36, *w[1:]) - signed(27, *w[1:])                       # 27 -> 36 intro brands
    b4 = signed(22, *i[1:]) - signed(17, *i[1:])                       # 17 -> 22 inbound brands
    b2 = base_rows["Renewals (2025 cash partners)"]["signed"]
    b5 = base_rows["Anchor tier"]["signed"] + base_rows["Cold, targeted test"]["signed"]
    base_add = {"B1": b1, "B2": b2, "B3": b3, "B4": b4, "B5": b5}

    # Stretch: same baseline; each bet takes its source's extra stretch value.
    # Bet 1 also takes the share of warm/inbound value from the 85% -> 90% proposal rate.
    sw, si = st_rows["Warm intros"]["signed"], st_rows["Inbound form"]["signed"]
    sw85, si85 = sw * .85 / .90, si * .85 / .90
    st_add = {
        "B1": b1 + (sw - sw85) + (si - si85),
        "B2": st_rows["Renewals (2025 cash partners)"]["signed"],
        "B3": b3 + (sw85 - base_rows["Warm intros"]["signed"]),
        "B4": b4 + (si85 - base_rows["Inbound form"]["signed"]),
        "B5": st_rows["Anchor tier"]["signed"] + st_rows["Cold, targeted test"]["signed"],
    }
    assert abs(baseline + sum(base_add.values()) - base["signed"]) < 1e-9
    assert abs(baseline + sum(st_add.values()) - st["signed"]) < 1e-9

    bets = []
    for k, (name, conf, pw, budget) in BETS.items():
        cb, cs = base_add[k] * K, st_add[k] * K
        bets.append(dict(id=k, name=name, cash_base_lakh=round(cb, 2), cash_stretch_lakh=round(cs, 2),
                         confidence=conf, person_weeks=pw, budget_inr=budget,
                         score=round((cb + cs) / 2 * conf / pw, 2)))
    bets.sort(key=lambda b: -b["score"])

    warm60 = base["signed"] - base_rows["Warm intros"]["signed"] * (1 - .60 / .75) - base_rows["Inbound form"]["signed"] * (1 - .60 / .75)
    out = dict(
        base=dict(signed_lakh=round(base["signed"], 2), cash_lakh=round(base["cash"], 2), deals=round(base["deals"], 1),
                  meetings=round(base["meetings"]), proposals=round(base["proposals"]), brands=base["brands"]),
        stretch=dict(signed_lakh=round(st["signed"], 2), cash_lakh=round(st["cash"], 2), deals=round(st["deals"], 1)),
        baseline_no_new_bets=dict(signed_lakh=round(baseline, 2), cash_lakh=round(baseline * K, 2)),
        bets_total_cash_lakh=dict(base=round(sum(base_add.values()) * K, 2), stretch=round(sum(st_add.values()) * K, 2)),
        bets=bets,
        sensitivity=dict(paid_early_70pct_cash_lakh=round(base["signed"] * CASH_SHARE * 0.70, 2),
                         warm_win_60pct_cash_lakh=round(warm60 * K, 2)),
        meetings_per_owner_per_week=round(base["meetings"] / 4 / 10, 2),
    )

    print("Source                          Brands  Deals  Base signed  Stretch signed")
    for k in BASE:
        print(f"{k:31s} {base_rows[k]['brands']:6d} {base_rows[k]['deals']:6.1f} {base_rows[k]['signed']:9.2f}L {st_rows[k]['signed']:12.2f}L")
    print(f"{'Total':31s} {base['brands']:6d} {base['deals']:6.1f} {base['signed']:9.2f}L {st['signed']:12.2f}L")
    print(f"Cash before fest: base Rs {base['cash']:.1f}L, stretch Rs {st['cash']:.1f}L")
    print(f"Baseline (no new bets) Rs {baseline*K:.1f}L + bets Rs {sum(base_add.values())*K:.1f}L = Base case Rs {base['cash']:.1f}L")
    print(f"Stretch: Rs {baseline*K:.1f}L + Rs {sum(st_add.values())*K:.1f}L = Rs {st['cash']:.1f}L")
    for b in bets:
        print(f"{b['id']} {b['name']:25s} base +{b['cash_base_lakh']:.1f}L  stretch +{b['cash_stretch_lakh']:.1f}L  score {b['score']:.2f}")
    print("Sensitivity:", out["sensitivity"])
    pathlib.Path(__file__).with_name("model_output.json").write_text(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
