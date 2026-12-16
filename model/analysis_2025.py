"""Checks the 2025 facts used in the deck, straight from the sponsor dataset.

Run:  python model/analysis_2025.py path/to/Sponsor_Dataset_1.xlsx
Needs pandas and openpyxl.
"""
import sys
import pandas as pd

WARM = {"SC02", "SC04", "SC05"}   # warm intros, partner interest form, creator referrals

def main(path):
    x = pd.read_excel(path, sheet_name=None)
    I = x["Sponsor interactions"].drop_duplicates("interaction_id")
    Q = x["Brand qualification"].drop_duplicates("history_id")
    H = x["Opportunity history"].drop_duplicates("history_id")
    O, B = x["Partner opportunities"], x["Brands"]

    q = Q.sort_values("effective_at").groupby("brand_id").tail(1)
    h = (H.sort_values("effective_at").groupby("opportunity_id").tail(1)
         .merge(O[["opportunity_id", "support_type", "sponsor_campaign_id"]], on="opportunity_id")
         .merge(B[["brand_id", "industry", "owner_name"]], on="brand_id"))
    reached = H.groupby("opportunity_id").stage.apply(set)
    h["warm"] = h.sponsor_campaign_id.isin(WARM)
    h["proposal"] = h.opportunity_id.map(lambda o: "proposal_sent" in reached[o])
    conf = h[h.stage == "partner_confirmed"]

    print("Dedupe:", len(x["Sponsor interactions"]), "->", len(I), "interactions;",
          len(x["Opportunity history"]), "->", len(H), "opportunity history rows")
    for grp, name in [(True, "Warm"), (False, "Cold")]:
        brands = q[q.sponsor_campaign_id.isin(WARM) == grp]
        held = I[(I.event_type == "meeting_held") & (I.sponsor_campaign_id.isin(WARM) == grp)].brand_id.nunique()
        hh = h[h.warm == grp]
        print(f"{name}: brands {len(brands)}, meetings {held}, proposals {hh.proposal.sum()}, "
              f"signed {(hh.stage == 'partner_confirmed').sum()}, value Rs {hh[hh.stage == 'partner_confirmed'].confirmed_value_inr.sum():,.0f}")
    print(f"Confirmed: {len(conf)} deals, Rs {conf.confirmed_value_inr.sum():,.0f}; "
          f"cash Rs {conf[conf.support_type == 'cash'].confirmed_value_inr.sum():,.0f} from "
          f"{conf[conf.support_type == 'cash'].brand_id.nunique()} partners")
    qual = q[q.qualification_status == "qualified"]
    no_opp = qual[~qual.brand_id.isin(O.brand_id)]
    print(f"Qualified {len(qual)}; no opportunity {len(no_opp)} ({no_opp.sponsor_campaign_id.isin(WARM).sum()} warm)")
    wq = qual[qual.sponsor_campaign_id.isin(WARM)]
    print(f"Warm qualified brands with an opportunity: {wq.brand_id.isin(O.brand_id).sum()} of {len(wq)} "
          f"({h[h.warm & h.proposal].shape[0]} warm opportunities reached proposal; one brand had two)")
    print("Open cold pipeline: Rs", f"{h[~h.warm & h.stage.isin(['prospecting','contacted','proposal_sent','negotiating'])].proposed_value_inr.sum():,.0f}")
    print(B.owner_name.value_counts().to_string())
    print(conf.groupby("industry").confirmed_value_inr.agg(["count", "sum", "mean"]).to_string())
    print("Lost:", h[h.stage == "lost"][["industry", "proposed_value_inr"]].value_counts().to_string())

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/Sponsor_Dataset_1.xlsx")
