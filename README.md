# Sponsor Growth Center

Dashboard, campaign and task manager, and AI copilot for the RISA Labs Growth APM assignment (Challenge B: sponsorship cash before the fest). Built on the CampusFest 2025 sponsor dataset.

**Author:** Pandya Kedar Rajeshkumar, IIT (BHU) Varanasi (23045092)
**Live app:** https://claude.ai/artifact/1b9exch6ZQEfPBewafcvac
The strategy deck and full write-up are submitted separately through the form.

## What's in this repo

```
index.html                    the whole app (HTML, CSS, JavaScript, no build step)
data.json                     cleaned sponsor data + simulated plan values (marked "sim")
data/build_data.py            rebuilds data.json from Sponsor_Dataset_1.xlsx
model/sponsorship_model.py    funnel and cash model behind the deck (base, stretch, bet scores)
model/analysis_2025.py        checks every 2025 fact used in the deck against the dataset
model/model_output.json       output of the model script
```

## Run it

- **Locally:** `python -m http.server`, then open http://localhost:8000. Edits save in your browser. To use the copilot, paste a Gemini API key in the Data tab.
- **Hosted:** use the live link above. Inside Claude, changes save to a shared database, and the copilot runs on Claude.
- **Vercel or GitHub Pages:** works as is, because `index.html` is at the root.

## Run the model

```bash
python model/sponsorship_model.py                                  # no packages needed
python model/analysis_2025.py data/Sponsor_Dataset_1.xlsx          # needs pandas, openpyxl
python data/build_data.py data/Sponsor_Dataset_1.xlsx              # writes data.json
```

The Excel file isn't committed. Put it in `data/` first.

Model output:

| | Base case (all bets) | Stretch |
|---|---|---|
| Signed value | ₹38.8L | ₹61.2L |
| Cash before the fest (× 90% cash × 90% paid early) | **₹31.5L** | **₹49.5L** |
| Baseline (no new bets) + bets | ₹13.4L + ₹18.1L | ₹13.4L + ₹36.1L |

Score = mid-case cash added × confidence ÷ person-weeks. In order:
1. Deal SLA + pay-to-lock: 1.8
2. Renewals + results pack: 1.2
3. Warm intro engine: 0.8
4. Inbound page: 0.5
5. Price tiers + anchor: 0.4

## What the app does

| Area | What you get |
|---|---|
| Overview | Pick any date (15 Jan to 20 Apr 2025). Brand funnel, targets vs actuals, cash forecast vs goal, weekly chart, and a "what needs attention" list with a Create task button on each item. |
| Campaigns | Attempts, brands, replies, meetings, qualified, deals, win rate, value, stuck deals and ₹ per deal. A Scale / Change / Stop rule for each campaign. Status, budget, spend and owner can be edited. |
| Pipeline | Edit stage, value, owner and cash received, and add deals. Each edit is saved as a new dated version, so earlier dates don't change. |
| Brands | Search and filter. Qualification can be edited. |
| Tasks | To do / doing / done, with owner, due date, priority and a link to a campaign, bet, deal or brand. Includes a change log. |
| Plan & bets | Edit the funnel model and the target recalculates. A live bet scorecard with the same KPIs and thresholds as the deck. |
| Copilot | Answers only from the app's data. It can query records at any date, compare dates and do exact sums. It says when the data can't answer. It drafts tasks and changes that save only after you click Confirm. |

## Data handling

- Exact duplicate rows removed by stable ID: interactions 953 → 950, qualification history 434 → 433, opportunity history 230 → 228.
- Every date shows the latest version on or before the end of that day (IST), so later outcomes never leak into earlier dates.
- Confirmed value is not cash received. Cash and in-kind are kept apart.
- Budget, spend, payment rates, starting win rates and the next-edition plan are simulated. They're tagged "sim" in the app and end in `_SIM` in what the copilot sees.

## Testing

- App numbers match `analysis_2025.py`: 24 deals, ₹22.4L, ₹20.0L cash, 18 qualified brands with no deal, and every campaign's counts.
- Edits were tested in a headless browser:
  - Confirming a deal changes today's count, and 1 March stays the same.
  - The task flow works.
  - Changes survive a reload.
  - A copilot draft saves only after Confirm.
- Works on a 390px phone screen.

## Limits

- The data is fictional and covers one fest.
- No cash receipts, lost reasons or sponsor-campaign spend in the source.
- Outside viewers of the hosted link save changes in their own browser only.
- The copilot needs Claude (hosted) or a Gemini key (self-hosted).
