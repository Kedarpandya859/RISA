# Sponsor Growth Center

A working growth tool for the RISA Labs Growth APM assignment, Challenge B: get as much sponsorship cash as possible before the fest. It runs on the CampusFest 2025 sponsor dataset.

**Author:** Pandya Kedar Rajeshkumar, IIT (BHU) Varanasi

| | |
|---|---|
| Live app | https://risa-growth-center-rose.vercel.app |
| 3-slide strategy deck (PDF) | [Google Drive](https://drive.google.com/file/d/18_QbycobNixn5AulRpuKQHPeT32Co7AF/view?usp=sharing) (copy in [docs/](docs/RISA_Growth_APM_Deck_Kedar.pdf)) |
| Strategy write-up: data, assumptions, every calculation | [docs/STRATEGY.md](docs/STRATEGY.md) |
| Model that produces every deck number | [model/sponsorship_model.py](model/sponsorship_model.py) |

What it does:
- **Dashboard:** where every number comes from the data, at any date you pick.
- **Campaign and task manager:** edits save to a real database, so every visitor sees them.
- **AI copilot:** runs on the server. It answers only from this data, shows its sums, and turns findings into tasks after you confirm.

---

## How it is built

```
Browser (index.html, app.js, styles.css)
  ├─ loads data.json            cleaned sponsor dataset (static, cached)
  ├─ metrics engine in app.js   funnel, campaigns, pipeline, forecast, bets: all recomputed on every change
  ├─ /api/state  ──────────────►  Vercel Function ──► Supabase Postgres (table risa_gc_docs)
  └─ /api/chat   ──────────────►  Vercel Function ──► Google Gemini API (gemini-3.5-flash)
         ▲                                                   │
         └──── tool calls run in the browser on the same engine ◄┘
```

- **Frontend:** plain HTML, CSS and JavaScript. No framework and no build step, so it loads fast and is easy to read.
- **`/api/state`:** reads and writes the team's edits in Supabase:
  - tasks
  - deal stage, value and owner changes
  - cash received
  - brand qualification
  - campaign status, budget, spend and notes
  - plan inputs and the change log

  Each edit is saved as a new dated version, so snapshots of earlier dates never change. If the database can't be reached, the app falls back to saving in the browser and says so in the header.
- **`/api/chat`:** one model round per request. The API key lives only in Vercel. When the model asks for a tool, the browser runs it on its own data engine and sends back the result. The copilot always works on exactly what the dashboard shows, including unsaved filters and the chosen date.

## The copilot

Each question sends the model:
- fixed rules
- a data dictionary
- a list of what the data does **not** track
- a live snapshot of the dashboard at the chosen date: funnel, totals, win rates, each campaign, owners, attention items, tasks and the plan

Tools the model can call:

| Tool | What it does |
|---|---|
| `query_records` | Filter, group and total any table (brands, opportunities, interactions, histories, campaigns, tasks, contacts) at any date. An unknown field returns the list of real fields. |
| `get_snapshot` | Full metrics for another date, to compare. |
| `get_opportunity_timeline` | Every dated version of one deal. |
| `calculate` | Exact arithmetic for every sum or ratio it reports. |
| `propose_task` / `propose_change` | Draft a task or a record change. **Nothing saves until the user clicks Confirm.** |

Rules it follows:
- Every number comes from the snapshot or a tool.
- Each point is marked as evidence, simulated or its own reasoning.
- It names the date it used and flags samples under 5.
- When the data can't answer, it says so. Example: asked "why were media deals lost?", it replies that there's no lost-reason data and only price is visible.

## What you can do in the app

| Tab | What it does |
|---|---|
| Overview | Pick any date from 15 Jan to 20 Apr 2025. Shows the brand funnel, targets vs actuals, a cash forecast vs goal, and a weekly chart. Also a "what needs attention" list with a **Create task** button on each item. |
| Campaigns | Per campaign: attempts, brands, positive replies, meetings, qualified, deals, win rate, value, stuck deals and ₹ per deal. A Scale / Change / Stop rule for each (Scale = 3+ deals and 60%+ win rate; Stop = 20+ attempts and 0 deals). Status, budget, spend, owner and notes are editable. |
| Pipeline | Edit stage, value, owner and cash received. Add deals. See a deal's history. Deals idle 5+ days get flagged. |
| Brands | Search and filter brands, and edit their qualification. |
| Tasks | To do / doing / done, with owner, due date, priority and a link to a campaign, bet, deal or brand. Includes a change log. |
| Plan & bets | The funnel model behind the deck: edit any rate and the target recalculates. A live bet scorecard: change confidence or effort and the ranking moves. |
| Data | Data quality notes, which values are simulated, assumption inputs, and reset. |

## Data handling

- **Duplicates:** exact repeats removed by stable ID. Interactions 953 → 950, qualification history 434 → 433, opportunity history 230 → 228.
- **Dates:** every date shows the latest version on or before the end of that day (IST). Later outcomes never leak into earlier dates.
- **Counting:** outreach attempts, brands, contacts, responding brands, qualified brands and deals are kept as separate counts.
- **Value vs cash:** confirmed value is not cash received. Cash deals (₹20.0L) and in-kind deals (₹2.4L) are kept apart.
- **Simulated values:** budget and spend, payment rates, starting win rates and the next-edition plan are assumptions. The app tags them `sim`, and the copilot sees them as `_SIM`.

## Run it locally

```bash
npm run dev:mock        # no keys needed: in-memory database + scripted model
# or, with real services:
cp .env.example .env    # fill AI_GATEWAY_API_KEY, SUPABASE_URL, SUPABASE_KEY
npm run dev             # http://localhost:3000
```

Needs Node 18+. There are no npm dependencies.

## Deploy your own

1. Import this repo in Vercel. No framework and no build command are needed.
2. Create the table: run `supabase/schema.sql` in your Supabase SQL editor.
3. Set these environment variables:
   - `SUPABASE_URL`
   - `SUPABASE_KEY` (publishable/anon key)
   - `AI_MODEL` (default `gemini-3.5-flash`; the live app uses this, with `AI_FALLBACK_MODELS` as backup)
   - a model key, one of:
     - nothing extra: on Vercel, AI Gateway works with the project's OIDC token once AI Gateway credit is enabled on the account
     - `GEMINI_API_KEY`: a free Google AI Studio key
     - `LLM_BASE_URL` + `LLM_API_KEY`: any other OpenAI-compatible API

## Model scripts

```bash
python model/sponsorship_model.py                                # numbers on slides 1 and 2
python model/analysis_2025.py data/Sponsor_Dataset_1.xlsx        # checks every 2025 fact in the deck
python data/build_data.py data/Sponsor_Dataset_1.xlsx            # rebuilds data.json
```

| | Base case (all bets) | Stretch |
|---|---|---|
| Signed value | ₹38.8L | ₹61.2L |
| Cash before the fest (× 90% cash × 90% paid early) | **₹31.5L** | **₹49.5L** |
| Baseline (no new bets) + bets | ₹13.4L + ₹18.1L | ₹13.4L + ₹36.1L |

## Testing done

- Dashboard numbers match `analysis_2025.py`: 24 deals, ₹22.4L confirmed, ₹20.0L cash, 18 qualified brands with no deal (12 warm), and every campaign's counts.
- End-to-end browser test against the API:
  - An edit made by one visitor (a deal confirmed, a campaign set to Stop) appears for a second visitor.
  - Earlier dates don't change.
  - The copilot's tool loop runs: query → draft task → Confirm → the task is saved for everyone.
- Works on a 390px phone screen.

## Limits

- The data is fictional and covers one fest.
- No cash receipts, lost reasons or sponsor-campaign spend in the source.
- The app has no login. Anyone with the link can edit the shared demo data, and **Reset** in the Data tab restores it.
- The chat rate limit is per server instance. It's a simple guard against abuse, not a hard quota.
