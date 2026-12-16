# RISA Labs Growth APM Assignment: Sponsorship Growth (Challenge B)

**Author:** Pandya Kedar Rajeshkumar, IIT (BHU) Varanasi (23045092)
**Track:** Challenge B, Sponsorship Growth (get as much sponsorship cash as possible before the fest)
**City:** Bengaluru

## Submission links

| What | Where |
|---|---|
| 3-slide strategy deck | [Google Drive](https://drive.google.com/file/d/18_QbycobNixn5AulRpuKQHPeT32Co7AF/view?usp=sharing) |
| Working product: dashboard, campaign and task manager, AI copilot | https://risa-growth-center-rose.vercel.app |
| GitHub repo: app code, server functions and model | https://github.com/Kedarpandya859/RISA |
| Strategy write-up: research, assumptions, calculations, framework, limits | this file |

Every number in the deck is coloured by where it comes from: blue = 2025 data, orange = our assumption, black = calculated from the two.

The GitHub repo holds the app (`index.html`, `app.js`, `styles.css`, `data.json`, server functions in `api/`) and three scripts:
- `model/sponsorship_model.py` reproduces every number on slides 1 and 2.
- `model/analysis_2025.py` checks each 2025 fact against the dataset.
- `data/build_data.py` rebuilds the app data from the Excel file.

---

## 1. Why this track and this city

**Why sponsorship.** RISA grows by winning institutions and pharma partners. That is a B2B pipeline: prospects, meetings, proposals, signed deals, cash. Sponsorship works the same way at fest scale. The sponsor data also shows one very clear pattern (section 3), which gives the plan something solid to stand on.

**Why Bengaluru.**
- Bengaluru Urban has 1,106 colleges, more than any other district in India (AISHE 2021-22).
- Bengaluru startups raised $4.6B in 2025, about 42% of India's startup funding (Inc42: $4.6B of about $11B). Inc42's list page rounds this to "close to 45%".
- The sponsor data's sectors (food and beverage, consumer/D2C, mobility, edtech, media) are the city's strongest startup sectors.

---

## 2. How I handled the data

**Source:** `Sponsor_Dataset_1.xlsx`, CampusFest 2025 (fictional, synthetic). I treat it as last year's edition of our fest.

| Step | What I did |
|---|---|
| Duplicates | Removed exact repeats by stable ID: interactions 953 → 950, qualification history 434 → 433, opportunity history 230 → 228. Checked that every duplicate row was identical before dropping it. |
| Snapshots | For any date, each brand's qualification and each deal's stage is the latest version dated on or before the end of that day (IST). Later outcomes never show up in earlier dates. |
| Counting | Kept these as separate counts, as the read-me asks: outreach attempts (370), brands (180), contacts (270), responding brands, qualified brands and deals. Repeat outreach is not a new brand. |
| Attribution | Activity uses the campaign on each interaction. Qualified brands use the qualification record's source campaign. Deals use the opportunity's originating campaign. |
| Value vs cash | Confirmed value is a reported amount, not cash received. I split cash deals (₹20.0L from 20 partners) from in-kind deals (₹2.4L) and model payment separately. |
| Activations | The 3 sponsor-to-attendee links show association only, not extra footfall. |

**Facts vs assumptions.** Anything simulated or assumed has a `sim` tag in the app. In what the copilot sees, these fields end in `_SIM`. That covers:
- campaign budget and spend (the source has none for sponsor campaigns)
- cash share and paid-early rates
- starting win rates
- the implied cash goal
- the next-edition plan

---

## 3. What the 2025 data says

| Source group | Brands | Meetings | Proposals | Signed | Value |
|---|---|---|---|---|---|
| Warm: intros, creator referrals, inbound form | 44 | 36 | 25 | **24 (96%)** | ₹22.4L |
| Cold: discovery email, LinkedIn, revival email | 136 | 24 | 21 | **0** | ₹0 |

One LinkedIn deal signed and then withdrew, so cold ended at 0.

- **Missed proposals:** 12 qualified warm brands never got a proposal. At a 75% win rate and ₹0.92L per deal, that is about ₹8L signed. 6 more unpitched brands were cold, where the win rate was 0%.
- **Proposal rate:** 25 of 36 qualified warm brands got a proposal (69%). Across all 60 qualified brands, 42 did (70%).
- **Stalled cold deals:** ₹14.4L of open cold deals didn't move in the last 13 days.
- **Owner load:** one person owned 126 of 180 brands; 58 of them went dormant.
- **Price:** media deals signed at about ₹70k on average, but all 6 media proposals at ₹1.25L were lost. The median signed deal was ₹92.5k.
- **Speed:** the median time from opportunity to signature was 10 days. The last signature came 10 days before the fest.
- **Targets:** 24 of 28 confirmed partnerships (revised goal); 60 of 55 qualified brands.

---

## 4. Slide 1 model: how high can we aim?

**Target:** cash in hand before the fest.

**Funnel per source:** `deals = brands × meet rate × proposal rate × sign rate`, then `signed value = deals × average deal`.

**Cash:** `cash = signed value × 90% cash share × 90% paid before fest`.
- The 90% cash share comes from 2025 (₹20.0L of ₹22.4L was cash).
- The 90% paid-early rate is an assumption. Bet 1's pay-to-lock terms are there to protect it.

| Source (base) | Brands | Meet | Proposal | Sign | Deals | Avg deal | Base | Stretch |
|---|---|---|---|---|---|---|---|---|
| Renewals (2025 cash partners) | 20 | 80% | 90% | 55% | 7.9 | ₹1.00L | ₹7.9L | ₹11.8L |
| Warm intros | 36 | 80% | 85% | 75% | 18.4 | ₹0.92L | ₹16.9L | ₹24.5L |
| Inbound form | 22 | 75% | 85% | 75% | 10.5 | ₹0.95L | ₹10.0L | ₹14.0L |
| Anchor tier | 10 | 40% | 75% | 25% | 0.8 | ₹4.00L | ₹3.0L | ₹9.0L |
| Cold, targeted test | 60 | 18% | 80% | 20% | 1.7 | ₹0.60L | ₹1.0L | ₹1.8L |
| **Total (exact)** | 148 | 76 meetings | 65 proposals | | **39.3** | ₹0.99L | **₹38.8L** | **₹61.2L** |
| **Cash before the fest** | | | | | | | **₹31.5L** | **₹49.5L** |

- Base cash: ₹38.84L × 0.9 × 0.9 = **₹31.5L**.
- Stretch cash: ₹61.15L × 0.9 × 0.9 = **₹49.5L**. Stretch uses 45 warm intros, 26 inbound brands, higher rates and anchor deals at ₹5L.
- The stretch rows add up to ₹61.1L when rounded; the exact total is ₹61.15L.

**Why renewals = 20.** 24 brands signed in 2025, but only 20 paid cash. The 4 in-kind partners don't add to a cash target.

**Why the rates are believable.**
- In 2025, intros got meetings 85% of the time and inbound 76%. Warm sources signed 96% of their proposals.
- I set the sign rate at 75% because more intros usually means weaker intros on average.
- Bet 1 raises the proposal rate from 69% to 85%.
- Renewal (55%) and anchor (25%) rates have no 2025 evidence, so they get the lowest confidence.

**Biggest risks.**
- If only 70% pays before the fest, base cash falls to ₹24.5L.
- If the warm win rate (intros and inbound) is 60%, it falls to ₹27.1L.

**Limits checked.**
- 76 meetings across 4 owners over 10 weeks is about 2 meetings per owner per week. In 2025 the team held 60.
- 50 sponsor slots plus a digital tier can hold the stretch deals.
- Every deal opens by T-20, signs by T-10 and pays by T-3.

---

## 5. Slide 2: how the bets are ranked

**Score = mid-case cash added (average of base and stretch, ₹L) × confidence ÷ person-weeks.**

Confidence levels:
- 0.9: proven in 2025 data
- 0.8: strong evidence
- 0.6: partly seen
- 0.3: never done

**How "cash added" is worked out.** Each bet is added in order on top of a **Baseline (no new bets)**. The baseline is 2025 volumes at the cautious 2026 rates: ₹16.5L signed, which is ₹13.4L cash.

1. **Deal SLA + pay-to-lock:** warm and inbound proposal rate goes to 85% (from 78% and 54%). Pay link in every proposal, 50% at signing, discount for paying in full upfront.
2. **Warm intro engine:** 27 → 36 brands.
3. **Inbound page:** 17 → 22 brands.
4. **Renewals + results pack:** a new source (20 cash partners).
5. **Price tiers + anchor:** the anchor's expected value, plus the 60-brand cold test.

In the stretch case, Bet 1 also gets the extra warm and inbound value that comes from the higher 90% proposal rate.

| Rank | Bet | Cash added base / stretch | Budget, effort | Confidence | Score |
|---|---|---|---|---|---|
| 1 | Deal SLA + pay-to-lock | ₹3.1L / ₹4.9L | ₹0, 2 person-weeks | 0.9 | 1.8 |
| 2 | Renewals + results pack | ₹6.4L / ₹9.6L | ₹15k, 4 | 0.6 | 1.2 |
| 3 | Warm intro engine | ₹3.4L / ₹8.5L | ₹40k, 6 | 0.8 | 0.8 |
| 4 | Inbound page | ₹1.8L / ₹4.5L | ₹50k, 4 | 0.6 | 0.5 |
| 5 | Price tiers + anchor | ₹3.3L / ₹8.7L | ₹30k, 5 | 0.3 | 0.4 |
| | **Total** | **₹18.1L / ₹36.1L** | ₹1.35L, 21 of 40 | | |

The two cases add up:
- **Baseline (no new bets) ₹13.4L + ₹18.1L = Base case (all bets) ₹31.5L.**
- **Stretch: ₹13.4L + ₹36.1L = ₹49.5L.**

Rows are rounded; totals use exact values. The top three bets give 72% of the base uplift for ₹55k of the ₹1.35L budget.

**What we stop:**
- cold email blasts (224 sent, 0 deals, 49 brands went silent, 7 opted out)
- revival emails (44 sent, 0 deals)
- chasing in-kind deals (no cash)

One small, targeted cold test stays, capped at 60 brands.

**Order:**
- Bet 1 starts first, since the other bets feed its pipeline.
- Bet 5 needs Bet 2's results pack.
- A brand counts once across Bets 3 and 4.

---

## 6. Slide 3: signals and thresholds

Each bet has one KPI and a plan rate. The rules to scale, change or stop are agreed before launch. These are the same KPIs and thresholds as the bet scorecard in the app.

| Bet | KPI | Plan | Scale | Stop | 2025 value |
|---|---|---|---|---|---|
| 1 Deal SLA + pay-to-lock | qualified brands with a proposal | 85% | 85%+ | under 60% | 70% |
| 2 Renewals | 2025 cash partners who renew | 40% (8 of 20) | 40%+ | under 15% | none yet |
| 3 Warm intros | intro brands that reach a meeting | 80% | 70%+ | under 40% | 85% |
| 4 Inbound | inbound brands that qualify | 75% | 60%+ | under 30% | 76% |
| 5 Tiers + anchor | anchor proposals sent | 3 | 1+ by week 6 | none by week 6 | none yet |

Note on Bets 3 and 4: the plan rate sits above the scale bar. The bar marks "good enough to add more volume", not "hit plan".

**Rules for the whole plan:**
- The forecast starts at 75% warm / 20% cold win rates and is re-fit every week from real outcomes. The app uses (wins + prior × 5) ÷ (closed deals + 5), which gives 93% warm and 8% cold on 2025 data.
- If the forecast stays under 85% of the target path for 2 weeks, cut the weakest bet and move its hours to Bet 3.
- If less than 70% of signed value is paid within 7 days, chase it and move new deals to upfront terms.
- Deals stuck 5+ days get flagged.
- Most tests have fewer than 30 brands, so we read direction weekly, not statistical significance.

---

## 7. The product: Sponsor Growth Center

| Need from the brief | How the app covers it |
|---|---|
| Measure | Pick any date from 15 Jan to 20 Apr 2025. Brand funnel with step conversion. Targets vs actuals (the target version in force on that date). Confirmed vs cash vs in-kind value, open pipeline, weighted forecast, projected cash vs goal, weekly chart. |
| Diagnose | Per campaign: attempts, brands, positive replies, meetings, qualified, deals, win rate, value, open and stale pipeline, ₹ per deal. Owner workload. Stale-deal flags (5+ days). A "what needs attention" list: gap to goal, qualified brands with no deal, stuck deals, campaigns with no deals, owner overload, high-priced losses. |
| Decide | A Scale / Change / Stop / Watch rule per campaign (Scale = 3+ deals and 60%+ win rate; Stop = 20+ attempts and 0 deals). An editable next-edition funnel model that recalculates the target. A live bet scorecard: change confidence or effort and the ranking moves. |
| Execute | Edit deal stage, value, owner and cash received. Add opportunities. Edit brand qualification and campaign status, budget, spend, owner and notes. Task board (to do / doing / done) with owner, due date, priority and a link to a campaign, bet, deal or brand. "Create task" from any insight. Change log. Each edit is saved as a new dated version, so every number and every earlier date stays consistent. |
| AI copilot | See section 8. |

**How changes are saved.**
- Every edit goes to a shared Supabase database through `/api/state`, so every visitor sees the same tasks and changes.
- If the database can't be reached, the app keeps working and saves in the browser, and says so in the top bar.
- The source data never changes.

---

## 8. AI copilot

- **Model:** Google Gemini (gemini-3.5-flash) through a Vercel serverless function. The API key stays on the server; the browser never sees it.
- **Each question sends:** fixed rules, a data dictionary, a list of what the data does **not** track, and a live snapshot of the app at the chosen date. The snapshot covers the funnel, totals, win rates, every campaign, owners, attention items, tasks and plan.
- **Tools the copilot can call:**
  - `query_records`: filter, group and total any table at any date. Asking for a field that doesn't exist returns the list of real fields.
  - `get_snapshot`: compare another date.
  - `get_opportunity_timeline`: every version of one deal.
  - `calculate`: exact sums.
  - `propose_task` / `propose_change`: drafts only. **Nothing saves until the user clicks Confirm.**
- **Rules it follows:**
  - Every number comes from the snapshot or a tool.
  - Each point is marked as evidence, simulated or its own reasoning.
  - It says which date it used and flags samples under 5.
  - When the data can't answer, it says so. Example: asked "Why were media deals lost?", it replies that there is no lost-reason data and only price shows.
- **Example from the app:**
  1. The copilot flags 18 qualified brands with no deal (12 warm).
  2. The user confirms.
  3. A task goes to the owner (Riya Kapoor) to send proposals.
  4. Next week, "qualified with a proposal" (now 70%) shows whether it worked.

---

## 9. Testing

**Numbers checked between Python (pandas) and the app:**
- 24 deals, ₹22.4L, ₹20.0L cash, ₹14.4L open
- 18 qualified brands with no deal (12 warm)
- every campaign's attempts, brands, meetings, qualified, deals and value
- the 15 March snapshot: 55 qualified, 17 deals, ₹15.05L, revised target
- plan tab: ₹38.8L signed, ₹31.5L cash

**Edits tested in a headless browser:**
- Confirming a deal moves today's count from 24 to 25; 1 March stays at 10.
- Entering cash received updates "cash recorded".
- Marking an unpitched brand unqualified drops the count from 18 to 17.
- Editing spend changes ₹ per deal.
- Insight → task works.
- Changes survive a reload.
- Copilot draft → Confirm creates the task and changes the campaign status.

**Layout:** works on a 390px phone screen with no sideways scrolling.

---

## 10. Setup

- **Hosted:** open https://risa-growth-center-rose.vercel.app. No login; the copilot is ready to use.
- **Self-host:** import the GitHub repo in Vercel, run `supabase/schema.sql` in Supabase, and set `SUPABASE_URL`, `SUPABASE_KEY` and `GEMINI_API_KEY` (steps in the repo README). Locally: `npm run dev:mock` runs it with no keys.
- **Rebuild the data / rerun the model:** `python data/build_data.py data/Sponsor_Dataset_1.xlsx` and `python model/sponsorship_model.py` (see the repo README).

---

## 11. Tools used

- Claude (Anthropic) for analysis, the deck and the code.
- Python (pandas, openpyxl) to clean the data and check numbers.
- Headless Chrome (Playwright) for testing.
- The app is plain HTML, CSS and JavaScript with no framework, deployed on Vercel:
  - Vercel serverless functions for the copilot (`/api/chat`) and shared saving (`/api/state`)
  - Supabase Postgres for the team's edits
  - Google Gemini API (gemini-3.5-flash) for the copilot; the key stays on the server
- Deck built with Claude Slides.
- No templates reused. All logic was written for this assignment and checked against the data.

---

## 12. Known limitations

- The data is fictional and covers one edition, so next-edition rates are informed guesses, not forecasts with error bars.
- No cash receipts in the source. "Projected cash" uses an assumed 90% paid-early rate, and "cash recorded" only counts what the team enters.
- No sponsor-campaign spend in the source. Budget and spend are simulated, so ₹ per deal is only illustrative.
- No lost reasons. The price finding is a likely cause, not a proven one.
- Anyone with the link can edit the shared database (no login), which suits a demo but not a real team.
- The copilot runs on the free Gemini tier. A warm answer takes about 5 seconds; the first question after a quiet spell can take about 30.
- Renewal and anchor bets have no history, which is why they get 0.6 and 0.3 confidence.

## Sources

- CampusFest 2025 Sponsor Dataset (assignment file).
- AISHE 2021-22, via South First: https://thesouthfirst.com/pti/karnataka-has-3rd-highest-number-of-colleges-in-india-aishe-report/
- Inc42, funded startups in Bengaluru (2025 funding): https://inc42.com/lists/top-30-funded-ecommerce-d2c-startups-in-bengaluru-2026-2/
