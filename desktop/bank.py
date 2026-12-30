"""Question bank for the 30-minute drill popup. Cross-industry on purpose.

STRUCTURE  - (id, type, prompt, reference tree)        -> train MECE problem structuring
FERMI      - (id, prompt, answer, unit, source/logic)  -> market sizing / estimation
CALIB      - (id, question, answer, unit)               -> 90% confidence intervals
ANSWER     - (id, prompt)                               -> answer-first (Pyramid Principle)
CASE_MATH  - generators returning (kind, prompt, answer, abs_tol, rel_tol, method)

Add your own: append a tuple with a new unique id. Ids are what the logs track.
"""
import math, random

# --------------------------------------------------------------------------- STRUCTURE IT
STRUCTURE = [
 ("S01", "Profitability", "A regional airline's profit fell 20% over two years. Why?",
  "Profit = Revenue − Costs\n"
  "• Revenue = passengers × avg fare (+ ancillary: bags, seats)\n"
  "    passengers = routes × flights × seats/flight × load factor\n"
  "• Costs = fixed (aircraft leases, maintenance, overhead) + variable (fuel, crew, airport fees)\n"
  "First check: which bucket moved? Then compare vs competitors - industry-wide (fuel) or us-only (share)?"),
 ("S02", "Profitability", "A hospital chain's operating margin dropped from 8% to 3%. Why?",
  "• Revenue = patient volume × revenue per patient\n"
  "    payer mix (commercial pays ~2× Medicare), acuity/case mix, outpatient shift\n"
  "• Costs = labor (staff nurses, agency/travel nurses, overtime) + supplies & drugs + fixed (facilities, IT)\n"
  "Hypothesis to test first: labor cost per adjusted patient day (agency nursing is the usual culprit)."),
 ("S03", "Profitability", "A gym chain grew members 10% but profit fell. Why?",
  "• Revenue per member: plan mix (cheap plans?), promos, churn of premium members\n"
  "• Cost side: new clubs not yet mature (fixed rent, low utilization), acquisition cost per new member\n"
  "• Segment it: mature clubs vs new clubs. Growth often comes from discounted plans or unprofitable new sites."),
 ("S04", "Profitability", "A newspaper's profit fell 40% in five years. Why?",
  "• Revenue = subscriptions (subs × price, print vs digital) + advertising (print vs digital: impressions × CPM)\n"
  "• Costs = newsroom (fixed) + print & distribution (fixed-ish, spread over fewer copies)\n"
  "Core issue: structural print ad decline + fixed print costs → negative operating leverage."),
 ("S05", "Profitability", "A coffee chain's sales are flat but store profit is falling. Why?",
  "• Sales flat = traffic × ticket → did one fall while the other rose?\n"
  "• COGS: coffee, dairy prices; mix shift to lower-margin items\n"
  "• Labor: wage increases, more staff per transaction (mobile orders)\n"
  "• Occupancy: rent renewals • Channel: delivery-app commissions (15-30%) eat margin"),
 ("S06", "Profitability", "A SaaS company's gross margin fell from 80% to 65%. Why?",
  "• Price side: discounting, cheaper plans → lower revenue per customer\n"
  "• COGS side: cloud hosting per customer, third-party/AI API costs, support & onboarding staff\n"
  "Analysis: cost-to-serve vs revenue per customer by cohort and plan - find which segment is underwater."),
 ("S07", "Market entry", "Should Starbucks enter India's tier-2 cities?",
  "1. Market: size & growth of out-of-home coffee, willingness to pay, café culture\n"
  "2. Competition: local chains (Café Coffee Day), tea culture, price points\n"
  "3. Capabilities: brand pull, supply chain, real estate, local partner (Tata JV)\n"
  "4. Economics: revenue/store vs rent + labor → payback per store\n"
  "5. Risks & entry mode: pilot cities, store format, pricing\n"
  "Decision rule: go if store payback < ~3-4 yrs in a pilot."),
 ("S08", "Market entry", "Should a US mattress brand expand to Germany?",
  "1. Market: size, online share of mattress sales, growth\n"
  "2. Customers: preferences (firmness, sizes differ), trial/return norms\n"
  "3. Competition: Emma etc. already strong DTC players\n"
  "4. Economics: CAC in Germany, shipping/returns cost of bulky goods, VAT\n"
  "5. Entry mode: own site vs Amazon.de vs retail partner"),
 ("S09", "Market entry", "Should Netflix launch a live sports package?",
  "1. Strategic fit: reduces churn? attracts new segments? ad tier value?\n"
  "2. Economics: rights cost vs incremental subs × ARPU + ad revenue\n"
  "3. Capability: live streaming tech at scale, production\n"
  "4. Competition: rights bidding vs Amazon, Disney/ESPN, Apple\n"
  "5. Risk: overpaying for rights - the winner's curse"),
 ("S10", "Market entry", "Should a Mexican cement company enter the US?",
  "1. Market: US demand by region (construction, infrastructure bill), prices\n"
  "2. Economics: cement is heavy → transport cost limits radius; plants or import terminals?\n"
  "3. Competition: incumbents' regional share and capacity utilization\n"
  "4. Entry mode: greenfield vs acquire a plant (usually acquire)\n"
  "5. Risks: tariffs, cyclicality, regulation"),
 ("S11", "Market entry", "Should an Indian edtech startup expand to Indonesia?",
  "1. Market: K-12/test-prep spend, smartphone penetration, ability to pay\n"
  "2. Product fit: language, curriculum differences → how much rebuild?\n"
  "3. Competition: local players (Ruangguru)\n"
  "4. Economics: CAC, conversion, ARPU vs India\n"
  "5. Entry mode & focus: is the home market won yet?"),
 ("S12", "Growth", "A SaaS company's growth stalled at $50M ARR. Why, and what do you do?",
  "Net new ARR = new + expansion − churn − contraction\n"
  "• New = leads × win rate × ACV (by segment and channel)\n"
  "• Expansion = seats/usage growth, upsell\n"
  "• Churn: logo churn vs revenue churn, by cohort\n"
  "Usually: initial market saturated → need new segment/product or fix churn."),
 ("S13", "Growth", "A DTC skincare brand wants to double revenue in three years. How?",
  "Revenue = customers × orders/customer/yr × AOV\n"
  "• New customers: paid, organic, creators, new channels (Amazon, retail)\n"
  "• Retention: repeat rate, subscription\n"
  "• AOV: bundles, price, new categories\n"
  "• New markets: international\n"
  "Size each lever → doubling = ~26% CAGR; which 2-3 levers can deliver it?"),
 ("S14", "Growth", "A bank wants to grow deposits 15% next year. How?",
  "Deposits = customers × average balance\n"
  "• Acquire: digital account opening, rate promos, branches, partnerships\n"
  "• Deepen: primary-account status (payroll), share of wallet\n"
  "• Retain: rate competitiveness, service\n"
  "Trade-off: paying higher rates grows deposits but compresses net interest margin."),
 ("S15", "Growth", "A ride-hailing app's trips per user are falling. Why?",
  "Trips/user = trip occasions × % choosing our app × % successfully served\n"
  "• Occasions: remote work, fewer nights out\n"
  "• Choice: price vs competitor/transit, loyalty programs\n"
  "• Served: driver supply → ETA, surge, cancellations\n"
  "Segment by city and user cohort."),
 ("S16", "Growth", "A hotel chain wants to raise revenue per available room (RevPAR). How?",
  "RevPAR = occupancy × average daily rate (ADR)\n"
  "• Occupancy: demand segments (business, leisure, groups), channels, loyalty\n"
  "• ADR: dynamic pricing, room mix/upgrades, length-of-stay rules\n"
  "Also profit: channel mix (OTA commissions 15-25%) and ancillary (F&B, parking)."),
 ("S17", "Pricing", "How would you price a new diabetes drug?",
  "1. Cost-based floor: R&D recovery, COGS (low for drugs)\n"
  "2. Competitor/reference: existing therapies' prices\n"
  "3. Value-based: outcomes vs alternatives (hospitalizations avoided, quality-adjusted life years)\n"
  "4. Payer access: list vs net after rebates, formulary placement\n"
  "Price sits between reference and value; set by payer willingness."),
 ("S18", "Pricing", "How should a stadium price tickets for a concert tour?",
  "• Demand by segment (superfans vs casual) and seat tier\n"
  "• Capacity & sell-through target\n"
  "• Dynamic pricing vs fixed; leakage to resale market\n"
  "• Total revenue per attendee: tickets + F&B + merch + parking\n"
  "• Brand/fan backlash constraint"),
 ("S19", "Pricing", "A software company wants to switch from per-seat to usage pricing. Good idea?",
  "1. Value metric: does usage track the value customers get?\n"
  "2. Revenue impact by segment: who pays more/less → churn risk\n"
  "3. Predictability for customer and for us (revenue volatility)\n"
  "4. Competition: what do rivals charge on?\n"
  "5. Implementation: metering, billing, sales comp"),
 ("S20", "Pricing", "Should an airline charge for carry-on bags?",
  "• Revenue: fee × % passengers paying\n"
  "• Demand loss: price-sensitive leisure vs business, competitor response\n"
  "• Ops: fewer bags → faster boarding (cost saving) or more checked bags\n"
  "• Brand: low-cost positioning vs full-service"),
 ("S21", "M&A", "Should Uber buy a grocery delivery startup?",
  "1. Strategic fit: grows Uber Eats frequency? cross-sell to riders?\n"
  "2. Target: unit economics, growth, tech, team\n"
  "3. Synergies: shared couriers/logistics, marketing, overlapping customers\n"
  "4. Valuation: price vs standalone value + synergies\n"
  "5. Integration & risk; alternative = build or partner"),
 ("S22", "M&A", "A PE fund wants to buy a chain of 200 dental clinics. What do you check?",
  "1. Market: demand growth, reimbursement trends, competition\n"
  "2. Target: same-clinic growth, margin per clinic, dentist retention\n"
  "3. Value creation: buy more clinics (roll-up), procurement, pricing, back office\n"
  "4. Price & exit: entry multiple vs exit multiple, leverage\n"
  "5. Risks: dentists leaving, regulation"),
 ("S23", "M&A", "Should Disney buy a video game studio?",
  "1. Why: IP monetization, younger audience, recurring revenue\n"
  "2. Alternatives: licensing IP (today's model) vs owning\n"
  "3. Target quality: hit rate, talent, pipeline\n"
  "4. Economics: price vs incremental profit over licensing\n"
  "5. Capability: Disney's past gaming exits - can it manage a studio?"),
 ("S24", "M&A", "Two regional banks want to merge. Will it create value?",
  "Value = synergies − premium paid − integration cost\n"
  "• Cost synergies: overlapping branches, IT systems, back office\n"
  "• Revenue synergies: cross-sell (usually overestimated)\n"
  "• Risks: deposit flight, IT conversion failure, regulatory approval"),
 ("S25", "VC screen", "Seed pitch: AI bookkeeping software for dentists. Invest?",
  "1. Team: founder-market fit (accounting + dental), technical ability\n"
  "2. Market: # dental practices × willingness to pay → can it be $100M+ ARR?\n"
  "3. Why now: AI cost/quality makes it newly possible\n"
  "4. Product & traction: pilots, retention, time saved\n"
  "5. Distribution: how to reach dentists cheaply (DSOs, software integrations)\n"
  "6. The risk that kills it: incumbents add the feature; vertical too small"),
 ("S26", "VC screen", "Series A: a marketplace for used construction equipment. Invest?",
  "• Liquidity: supply and demand density by region, time-to-sell\n"
  "• Take rate & unit economics: GMV × take rate vs CAC both sides\n"
  "• Trust: inspection, financing, logistics → can these be monetized?\n"
  "• Competition: dealers, auctions (Ritchie Bros)\n"
  "• Cohort retention of buyers and sellers"),
 ("S27", "VC screen", "Seed: a meal-kit service for diabetics. Invest?",
  "• Market: # diabetics × % willing to pay ~$X/week\n"
  "• Retention: meal kits churn heavily - why would this be different?\n"
  "• Distribution: payers/employers covering it as medical nutrition?\n"
  "• Unit economics: food + delivery cost vs price\n"
  "• Clinical proof: does it improve A1c? That unlocks payers."),
 ("S28", "VC screen", "Series B: a B2B payments startup claims 3× year-over-year growth. What do you check?",
  "• Growth quality: revenue vs payment volume; customer concentration (top 5 = ?%)\n"
  "• Net revenue retention by cohort\n"
  "• Take rate trend (compressing?)\n"
  "• Gross margin & loss rates (fraud, credit)\n"
  "• Efficiency: burn multiple = net burn / net new ARR"),
 ("S29", "VC screen", "Pre-seed: a solo founder building an app to split rent among roommates. Invest?",
  "• Problem severity: is it a painkiller or a vitamin? (Venmo/Splitwise exist)\n"
  "• Business model: who pays? payments float, landlord side?\n"
  "• Market size ceiling\n"
  "• Founder: speed, insight others missed\n"
  "Likely pass unless there's a wedge to a bigger market (rent payments, credit building)."),
 ("S30", "Operations", "A restaurant chain's wait times doubled. Why?",
  "Process: order → kitchen → serve → pay\n"
  "• Demand side: more customers at peak? delivery orders competing for the kitchen?\n"
  "• Capacity side: staffing levels, turnover/new staff, menu complexity, equipment\n"
  "• Find the bottleneck step (time each one) - fix the constraint, not everything"),
 ("S31", "Operations", "An e-commerce warehouse ships 15% of orders late. Why?",
  "• Inbound: stockouts/backorders, receiving delays\n"
  "• Pick-pack: labor shortfall at peaks, layout, wave planning\n"
  "• Outbound: carrier pickup cutoffs, label errors\n"
  "• Demand: volume spikes vs capacity plan\n"
  "Measure: late orders by root cause code → Pareto."),
 ("S32", "Operations", "A hospital emergency room has 6-hour waits. Why?",
  "Flow: arrival → triage → doctor → tests → decision → admit/discharge\n"
  "• Inflow: volume, non-urgent visits (no primary care access)\n"
  "• Throughput: doctor/nurse staffing, test turnaround\n"
  "• Outflow: 'boarding' - admitted patients waiting for inpatient beds (often the real bottleneck)"),
 ("S33", "Operations", "A factory's defect rate rose from 1% to 4%. Why?",
  "Look for what changed: the 5 Ms\n"
  "• Materials (new supplier?) • Machines (maintenance, calibration)\n"
  "• Methods (process change) • Manpower (new staff, training)\n"
  "• Measurement (did inspection change?)\n"
  "Cut by line, shift, product, supplier → find where defects cluster."),
 ("S34", "Operations", "A call center's customer satisfaction scores fell. Why?",
  "• Access: wait time, abandonment\n"
  "• Resolution: first-contact resolution, transfers\n"
  "• Experience: agent skill/attitude, scripts\n"
  "• Mix: are more calls about a new problem (product defect, billing change)?\n"
  "Often the fix is upstream - remove the reason people call."),
 ("S35", "Cost cutting", "A university must cut costs 15% without hurting its rankings. How?",
  "Map costs: faculty, admin staff, facilities, student services, athletics\n"
  "• Protect what drives rankings (faculty research, outcomes)\n"
  "• Admin: shared services, procurement, headcount growth vs enrollment\n"
  "• Facilities: space utilization, energy\n"
  "• Programs: low-enrollment programs (consolidate)"),
 ("S36", "Cost cutting", "An airline must cut $500M in costs. Where?",
  "Cost base: fuel ~25-30%, labor ~30%, aircraft, maintenance, airport fees, distribution, overhead\n"
  "• Fuel: fleet renewal, efficiency ops\n"
  "• Labor: productivity, scheduling (unions = constraint)\n"
  "• Network: cut unprofitable routes\n"
  "• Distribution & overhead: direct booking, procurement\n"
  "Size each against $500M; avoid cuts that hurt revenue/safety."),
 ("S37", "Public sector", "Reduce traffic deaths in a city by 30%. How?",
  "Deaths = exposure (miles traveled) × crash rate per mile × fatality rate per crash\n"
  "• Exposure: transit, safer modes\n"
  "• Crash rate: speed limits/cameras, road design, drunk-driving enforcement\n"
  "• Fatality: speed (biggest driver), vehicle safety, EMS response\n"
  "Focus on high-injury corridors - a few roads cause most deaths."),
 ("S38", "Public sector", "Increase vaccination rates in a rural state. How?",
  "Funnel: aware → willing → able to access → completes doses\n"
  "• Willingness: trusted messengers (local doctors, pastors), misinformation\n"
  "• Access: distance, hours, pharmacies, mobile clinics, cost\n"
  "• Completion: reminders\n"
  "Segment: hesitant vs unable - different fixes."),
 ("S39", "Public sector", "Reduce homelessness in Los Angeles. Where do you start?",
  "Stock = inflow − outflow\n"
  "• Inflow: evictions, rent burden, discharge from jails/hospitals/foster care\n"
  "• Outflow: housing supply (permanent & interim), services (mental health, addiction)\n"
  "• Root driver: housing cost vs income\n"
  "Prevention (inflow) is usually cheaper per person than rehousing."),
 ("S40", "Investment", "Should a city build a new stadium with public money?",
  "• Costs: construction, land, ongoing maintenance, opportunity cost of funds\n"
  "• Benefits: tax revenue, jobs, tourism - but most spending is substitution (local money moving)\n"
  "• Evidence: economists find little net growth from stadiums\n"
  "• Alternatives & negotiating leverage (team threatens to leave)"),
 ("S41", "Investment", "Should a retailer close 20% of its stores?",
  "• Store-level profit: 4-wall contribution incl. rent, after allocating nothing else\n"
  "• Halo: online sales near stores drop when a store closes\n"
  "• Transfer: % of sales that move to nearby stores\n"
  "• Exit costs: lease terms, severance\n"
  "Close where contribution after transfer & halo < 0."),
 ("S42", "Investment", "Should an automaker build its own battery plant?",
  "Make vs buy:\n"
  "• Cost: own cost per kWh vs supplier price, at expected volume\n"
  "• Strategic: supply security, differentiation (range, cost)\n"
  "• Capability: chemistry know-how, partner (JV)?\n"
  "• Risk: capital ($B), technology shifts, demand uncertainty\n"
  "• Incentives: IRA tax credits for US production"),
 ("S43", "Investment", "Should a company move manufacturing from China to Vietnam?",
  "• Landed cost: labor, materials, freight, tariffs, duties\n"
  "• Capability: supplier ecosystem, quality, scale\n"
  "• Risk: geopolitics/tariffs vs transition risk\n"
  "• Transition: time, dual-sourcing period cost\n"
  "Often: split (China + 1), not full move."),
 ("S44", "Diagnosis", "A fashion brand's return rate rose from 20% to 30%. Why?",
  "• Product: fit/sizing issues, quality, new styles\n"
  "• Customer: new channel/customer mix (more first-time buyers, bracketing)\n"
  "• Expectation gap: photos, descriptions, size guides\n"
  "• Policy: easier/free returns\n"
  "Cut returns by reason code × SKU × channel."),
 ("S45", "Strategy", "Should a grocery chain launch a private-label brand?",
  "• Economics: private label margin is higher (no brand markup), even at a lower price\n"
  "• Customer: value perception, quality, loyalty effect\n"
  "• Supplier: manufacturing partners, branded-supplier reaction (promo funding)\n"
  "• Categories: start where brands matter least (staples)"),
 ("S46", "Investment", "Will a new EV fast-charging station pay back its cost?",
  "Payback = capex / annual profit\n"
  "• Revenue = chargers × sessions/day × kWh/session × margin per kWh\n"
  "• Costs: electricity (demand charges!), maintenance, site lease\n"
  "• Capex: chargers, grid connection, minus incentives\n"
  "Key driver: utilization - EV adoption near the site."),
 ("S47", "Strategy", "Your team proposes 'growing market share 20% with better AI'. What is missing (Rumelt)?",
  "Good Strategy Kernel (Good Strategy Bad Strategy):\n"
  "1. Diagnosis: what exact obstacle is blocking profit or growth?\n"
  "2. Guiding Policy: what specific approach overcomes that obstacle (and what do we say NO to)?\n"
  "3. Coherent Actions: coordinated moves (pricing, ops, hiring) reinforcing each other\n"
  "Bad strategy = fluff + wishful targets without naming the crux."),
 ("S48", "Diagnosis", "A dominant retail brand keeps growing revenue while cash reserves fall. Structure Decline (Collins).",
  "5 Stages of Decline (How The Mighty Fall):\n"
  "• Stage 1 Hubris: attributing success to greatness instead of the flywheel\n"
  "• Stage 2 Undisciplined pursuit of more: expanding outside core economics\n"
  "• Stage 3 Denial of risk: explaining away bad cohort/unit numbers\n"
  "• Check: ROIC vs cost of capital, same-store/cohort economics, debt maturity."),
 ("S49", "Persuasion", "How should an enterprise sales team raise renewal + upsell without discounting (Cialdini)?",
  "6 Levers of Influence:\n"
  "1. Reciprocity: deliver an unasked diagnostic/ROI audit before asking for renewal\n"
  "2. Commitment & consistency: lock small operational milestones & Champion notes early\n"
  "3. Social proof: peer case studies from the exact same industry/size\n"
  "4. Authority + Liking + Scarcity: benchmark data + clear cutoff for onboarding slots."),
 ("S50", "Macro & Empire", "A country has rising debt/GDP, widening wealth gap, and currency strain. Diagnose it (Dalio).",
  "Big Cycle Pillars (Changing World Order):\n"
  "• Internal order: debt/productivity balance, wealth/values gap, institutional trust\n"
  "• External order: trade competitiveness, military/tech lead, reserve currency status\n"
  "• Policy fork: print money (currency debasement / inflation) vs austerity (deflation)\n"
  "Track: real interest rates, FX reserves, productivity vs debt service."),
 ("S51", "Decision Hygiene", "Six interviewers rate the same candidate wildly differently. Fix the process (Kahneman Noise).",
  "Noise Audit & Decision Hygiene:\n"
  "• Decompose: split the job into 4-5 independent dimensions scored separately\n"
  "• Independence: record written scores BEFORE group discussion (stop cascade bias)\n"
  "• Anchors: define concrete 1-5 behavioral rubrics per dimension\n"
  "Check variance across raters on identical scorecards."),
 ("S52", "Governance", "How do billion-dollar fraud/accounting failures go undetected for years (Enron)?",
  "• Incentives: comp tied to short-term stock price or MTM (mark-to-market) booked day 1\n"
  "• Governance: weak board/audit independence, conflicted auditors earning consulting fees\n"
  "• Complexity shield: SPVs / off-balance-sheet debt hiding cash flow divergence\n"
  "Smoke alarm: net income growing while operating cash flow lags or turns negative."),
]

# --------------------------------------------------------------------------- FERMI
# (id, prompt, answer, unit, note). Score = within 2x is good; within 1.5x is great.
FERMI = [
 ("F01", "How many gas stations are there in the US?", 145_000, "stations", "~335M people, ~2,300 people per station"),
 ("F02", "How many babies are born in the US each year?", 3_600_000, "births", "335M × ~11 births per 1,000"),
 ("F03", "How many Starbucks stores are there in the US?", 16_000, "stores", "~1 per 20K people"),
 ("F04", "How many diapers does one baby use in a year?", 2_500, "diapers", "~7/day newborn falling to ~5/day"),
 ("F05", "How many flights does the FAA handle per day?", 45_000, "flights", "FAA publicly cites ~45,000"),
 ("F06", "How many smartphones are sold worldwide per year?", 1_200_000_000, "phones", "~5B users ÷ ~4-year life"),
 ("F07", "How many dentists are there in the US?", 200_000, "dentists", "~1 per 1,700 people"),
 ("F08", "How many McDonald's restaurants are there worldwide?", 42_000, "restaurants", "~14K US + ~28K international"),
 ("F09", "How many new cars and light trucks are sold in the US per year?", 15_500_000, "vehicles", "~285M vehicles ÷ ~18-yr life"),
 ("F10", "How many weddings happen in the US per year?", 2_000_000, "weddings", "~6 per 1,000 people"),
 ("F11", "How many babies are born worldwide per year?", 130_000_000, "births", "8B × ~17 per 1,000"),
 ("F12", "How many households are there in the US?", 130_000_000, "households", "335M ÷ 2.5 per household"),
 ("F13", "How many hospitals are there in the US?", 6_100, "hospitals", "~1 per 55K people"),
 ("F14", "How many retail pharmacies are there in the US?", 60_000, "pharmacies", "~1 per 5.5K people"),
 ("F15", "How many airline passengers fly worldwide per year?", 5_000_000_000, "passenger trips", "IATA ~5B (2024)"),
 ("F16", "How many school buses are there in the US?", 480_000, "buses", "~25M riders ÷ ~50 per bus (2 runs)"),
 ("F17", "How many public schools are there in the US?", 99_000, "schools", "~50M students ÷ ~500 each"),
 ("F18", "How many Walmart stores are there in the US?", 4_600, "stores", "~1 per 73K people"),
 ("F19", "What were total US e-commerce sales in 2023 (in $)?", 1_100_000_000_000, "$", "~15% of ~$7T retail"),
 ("F20", "How many electric cars were sold worldwide in 2023?", 14_000_000, "EVs", "~18% of ~75M cars"),
 ("F21", "How many teachers are there in the US (K-12)?", 3_800_000, "teachers", "~55M students ÷ ~15 per teacher"),
 ("F22", "How many Uber trips happen worldwide per day (2023)?", 26_000_000, "trips", "~9.4B trips/yr ÷ 365"),
 ("F23", "How many paid Netflix subscribers were there at end of 2024?", 300_000_000, "subscribers", "Netflix reported ~302M"),
 ("F24", "How much do Americans spend on Halloween candy per year (in $)?", 3_600_000_000, "$", "NRF ~$3.6B"),
 ("F25", "How many tennis balls are used at Wimbledon each year?", 55_000, "balls", "~650 matches, new balls every 9 games"),
 ("F26", "How much do Americans spend on Mother's Day per year (in $)?", 33_000_000_000, "$", "NRF 2024 ~$33.5B"),
 ("F27", "How many cups of coffee do Americans drink per day?", 450_000_000, "cups", "~2/3 of adults × ~3 cups"),
 ("F28", "How many yellow taxi medallions are there in New York City?", 13_500, "medallions", "fixed by city since 1937 (~13.5K)"),
 ("F29", "How many active Apple devices were there worldwide in 2023?", 2_000_000_000, "devices", "Apple reported 2B (Feb 2023)"),
 ("F30", "How many US adults have a credit card?", 190_000_000, "adults", "~260M adults × ~75%"),
]

# --------------------------------------------------------------------------- CALIBRATION
# (id, question, answer, unit). Give a range you're 90% sure contains it.
CALIB = [
 ("C01", "Year Amazon was founded", 1994, "year"),
 ("C02", "Year Shopify went public (IPO)", 2015, "year"),
 ("C03", "Height of Mount Everest", 8849, "meters"),
 ("C04", "US GDP in 2023", 27.4, "$ trillion"),
 ("C05", "World population in 2024", 8.1, "billion"),
 ("C06", "India's population in 2024", 1.44, "billion"),
 ("C07", "Apple revenue in fiscal 2023", 383, "$ billion"),
 ("C08", "Walmart revenue in fiscal 2024 (year ending Jan 2024)", 648, "$ billion"),
 ("C09", "Year the first iPhone launched", 2007, "year"),
 ("C10", "Length of the Amazon river", 6400, "km"),
 ("C11", "Number of UN member states", 193, "countries"),
 ("C12", "Year Tesla went public (IPO)", 2010, "year"),
 ("C13", "Year Google was founded", 1998, "year"),
 ("C14", "Year Nike's predecessor (Blue Ribbon Sports) was founded", 1964, "year"),
 ("C15", "Year Coca-Cola was invented", 1886, "year"),
 ("C16", "Speed of sound in air at 20°C", 343, "m/s"),
 ("C17", "Year the Berlin Wall fell", 1989, "year"),
 ("C18", "US federal minimum wage (2024)", 7.25, "$ per hour"),
 ("C19", "Year Microsoft was founded", 1975, "year"),
 ("C20", "Year Netflix was founded", 1997, "year"),
 ("C21", "Year the Ford Model T was introduced", 1908, "year"),
 ("C22", "Population of California (2024)", 39, "million"),
 ("C23", "Population of Texas (2024)", 30.5, "million"),
 ("C24", "Population of Los Angeles County", 9.7, "million"),
 ("C25", "Year McKinsey & Company was founded", 1926, "year"),
 ("C26", "Year the first Starbucks store opened", 1971, "year"),
 ("C27", "Peak US Fed funds rate (upper bound) in 2023", 5.5, "%"),
 ("C28", "Year Sequoia Capital was founded", 1972, "year"),
 ("C29", "Year the Bitcoin whitepaper was published", 2008, "year"),
 ("C30", "Average distance from Earth to the Moon", 384_400, "km"),
 ("C31", "Year Shopify was founded", 2006, "year"),
 ("C32", "Year Alibaba was founded", 1999, "year"),
 ("C33", "Year Amazon Prime launched", 2005, "year"),
 ("C34", "Price Google paid for YouTube (2006)", 1.65, "$ billion"),
 ("C35", "Price Facebook paid for Instagram (2012)", 1.0, "$ billion"),
 ("C36", "Announced price Facebook paid for WhatsApp (2014)", 19, "$ billion"),
 ("C37", "Price Microsoft paid for LinkedIn (2016)", 26.2, "$ billion"),
 ("C38", "Price Amazon paid for Whole Foods (2017)", 13.7, "$ billion"),
 ("C39", "Price Elon Musk paid for Twitter (2022)", 44, "$ billion"),
 ("C40", "Population of greater Tokyo metro area", 37, "million"),
 ("C41", "Year Facebook was founded", 2004, "year"),
 ("C42", "Year World Wide Web was proposed by Tim Berners-Lee", 1989, "year"),
 ("C43", "Distance New York to Los Angeles (straight line)", 2450, "miles"),
 ("C44", "Number of countries in the European Union (2024)", 27, "countries"),
 ("C45", "Year the S&P 500 index was launched (500-stock version)", 1957, "year"),
 ("C46", "Year US Federal Reserve System was created (Owen-Glass Act)", 1913, "year"),
 ("C47", "Year Bretton Woods gold-dollar peg ended (Nixon shock)", 1971, "year"),
 ("C48", "Enron peak market capitalization before 2001 collapse", 60, "$ billion"),
 ("C49", "Duration of World War I in years", 4.3, "years"),
 ("C50", "Year the Roman Republic effectively ended (Augustus becomes princeps)", -27, "year BCE (negative)"),
 ("C51", "Peak US inflation CPI YoY in June 2022", 9.1, "%"),
 ("C52", "Year Edward Bernays published 'Propaganda'", 1928, "year"),
]

# --------------------------------------------------------------------------- ANSWER FIRST
ANSWER = [
 ("A01", "CEO: Should we offer free shipping on all orders?"),
 ("A02", "Investor: Why should I invest in your company instead of a competitor?"),
 ("A03", "Board member: Why did revenue miss plan last quarter?"),
 ("A04", "Your manager: Should we hire one more analyst or buy a software tool?"),
 ("A05", "CFO: Should we raise prices 5% next month?"),
 ("A06", "Partner at a VC firm: Is the meal-kit market a good place to invest now?"),
 ("A07", "Client: Should our restaurant chain launch delivery-only kitchens?"),
 ("A08", "CEO: Should we open our first physical store?"),
 ("A09", "Interviewer: Why do you want to work in consulting?"),
 ("A10", "Client: Is it worth moving our IT systems to the cloud?"),
 ("A11", "Board: Should we expand to Canada or the UK first?"),
 ("A12", "Manager: Why did our customer satisfaction drop this month?"),
 ("A13", "CEO: Should we cut the marketing budget 20% to protect profit?"),
 ("A14", "Friend: Should I take the higher-paying job or the one with better learning?"),
 ("A15", "Investor: Is Tesla overvalued?"),
 ("A16", "City mayor: Should we make public buses free?"),
 ("A17", "Client: Should we build our own app or keep using a marketplace?"),
 ("A18", "CEO: Should we launch a cheaper second brand?"),
 ("A19", "Hiring manager: What's the biggest mistake you've made at work?"),
 ("A20", "Client: Should we sell on Amazon?"),
 ("A21", "COO: Should we bring our warehouse in-house or keep the 3PL?"),
 ("A22", "CEO: Is AI going to change our business in the next 2 years?"),
 ("A23", "Founder: Should I raise money now or wait 6 months?"),
 ("A24", "Board: Should we buy back stock or invest in growth?"),
 ("A25", "Client: Why is our employee turnover so high?"),
 ("A26", "CEO: Should we pay influencers flat fees or commission only?"),
 ("A27", "Hospital CEO: Should we add a new outpatient surgery center?"),
 ("A28", "Your manager: Is the forecast good enough to plan next quarter's buy?"),
 ("A29", "Client: Should we enter the pet food market?"),
 ("A30", "CEO: What is the single biggest risk to our business next year?"),
 ("A31", "Founder: Using Munger's inversion, how could we guarantee this product fails in 12 months?"),
 ("A32", "VP Sales: What is our single diagnostic crux before launching an enterprise push (Rumelt)?"),
 ("A33", "Vendor negotiation: They want +12% price increase. Open with Voss's tactical empathy."),
 ("A34", "CEO: Our cash flow lags reported profit for three straight quarters. Flag the red line."),
 ("A35", "Committee: How do we prevent groupthink before approving a $20M acquisition (Kahneman Noise)?"),
 ("A36", "Board: Separate moral outrage from dollar ROI on automating 30% of warehouse ops."),
]

# --------------------------------------------------------------------------- BOOK MODELS (8 PILLARS)
# (id, pillar, book, lesson, prompt, reference)
BOOKS = [
 ("B01", "1 Philosophy & Strategy", "Poor Charlie's Almanack — C. Munger",
  "• Mental-model latticework: solve problems across economics, psychology, incentives, and engineering—avoid 'man with a hammer' syndrome.\n"
  "• Inversion: instead of only asking how to succeed, list every sure way to ruin the plan and eliminate them.\n"
  "• Lollapalooza effects: when 3–4 psychological biases or incentives point the same way, outcomes turn extreme.",
  "Apply inversion + incentive check to an AI or supply-chain initiative you are considering: what destroys it fastest?",
  "1. Name 2 failure modes via inversion (e.g., dirty SKU data, misaligned buyer incentives).\n"
  "2. Check 'show me the incentive, I will show you the outcome' across sales, ops, and finance.\n"
  "3. Design a guardrail around the top Lollapalooza bias (overconfidence + social proof)."),
 ("B02", "1 Philosophy & Strategy", "Good Strategy Bad Strategy — R. Rumelt",
  "• Bad strategy mistakes fluff, wishful financial goals, and buzzwords for strategy.\n"
  "• Good strategy has 3 parts (Kernel): Diagnosis (name the true obstacle), Guiding Policy (overall approach), Coherent Actions.\n"
  "• Proximate objectives + leverage: concentrate scarce resources on the single pivot point where effort multiplies.",
  "Rewrite a vague goal ('Double EBITDA with AI') into Rumelt's 3-part Kernel for an inventory business.",
  "Diagnosis: working capital trapped in slow C-SKUs over 90-day overseas lead times.\n"
  "Guiding Policy: shift buys to rolling 4-week probabilistic replenishment on top 20% A-SKUs and liquidate deadstock.\n"
  "Coherent Actions: SKU cutoff rules, supplier MOQ renegotiation, weekly S&OP freeze."),
 ("B03", "1 Philosophy & Strategy", "Meditations — Marcus Aurelius",
  "• Dichotomy of control: separate what depends cleanly on your judgment/action from external noise.\n"
  "• Objective representation: strip dramatic adjectives off events and describe raw physical facts first.\n"
  "• Obstacle as fuel: use setbacks as data for adaptation rather than emotional rumination.",
  "A major supplier misses a vessel slot by 3 weeks before peak season. Frame your response in Stoic operational terms.",
  "External event (out of control now): shipment missed cutoff.\n"
  "Objective response (in control): quantify safety-stock burn days, air-freight top 15% revenue SKUs, notify key accounts early, tighten lead-time buffer next PO."),
 ("B04", "2 Persuasion & Influence", "Influence — R. Cialdini",
  "• Six core triggers: Reciprocity, Commitment/Consistency, Social Proof, Authority, Liking, Scarcity (plus Unity).\n"
  "• People decide via fast cognitive shortcuts before rationalizing with spreadsheets.\n"
  "• Ethical leverage: stack Reciprocity (give genuine value first) + Social Proof from true peers.",
  "Design a 3-step cold pitch to a DTC COO for an open-to-buy/forecasting audit using 3 Cialdini triggers.",
  "1. Reciprocity: send a free 1-page stockout & cash-lock diagnostic on their public SKU lineup.\n"
  "2. Authority + Social Proof: cite exact verified metrics (<15% WMAPE, $150K cash freed at similar $50M brand).\n"
  "3. Commitment: ask for a tiny 15-minute data review, not a full annual contract."),
 ("B05", "2 Persuasion & Influence", "Never Split the Difference — C. Voss",
  "• Tactical empathy & labeling ('It seems like...', 'It sounds like...') defuses defensiveness faster than logic.\n"
  "• Mirroring (repeating the last 1–3 words) pulls hidden constraints out of the counterparty.\n"
  "• Calibrated 'How/What' questions ('How am I supposed to do that?') force the other side to solve your constraint.",
  "A vendor demands a 10% price hike with a 4-week payment term. Write a 2-sentence Voss response.",
  "'It sounds like raw material costs are squeezing your factory margins right now, and you want certainty on cash timing. How can we keep unit cost flat if we commit to predictable quarterly volume instead?'"),
 ("B06", "3 Neuroscience & Decision-Making", "Behave — R. Sapolsky",
  "• Behavior flows from multi-scale causes: seconds before (amygdala vs prefrontal cortex), hours (cortisol/hunger/fatigue), years (incentives/culture).\n"
  "• Stress & sleep debt shrink prefrontal executive control, pushing people toward reactive, short-term choices.\n"
  "• High-stakes decisions need physiological calm and cognitive distance before pulling the trigger.",
  "Notice two biological factors that degrade trading or executive judgment—and name a procedural rule to counter them.",
  "Acute stress/cortisol spikes & sleep deprivation shift activity from prefrontal analysis to threat reactivity.\n"
  "Rule: enforce pre-market position checklists, hard stop limits, and zero impulsive trades when tired or upset."),
 ("B07", "3 Neuroscience & Decision-Making", "Noise — D. Kahneman et al.",
  "• Bias = average error in one direction; Noise = unwanted scatter across judges or days on the SAME facts.\n"
  "• Two cures: Decision Hygiene—split complex judgments into independent sub-scores and score silently before discussing.\n"
  "• Structured formulas / checklists beat pure intuition whenever base rates and repeatable variables exist.",
  "How would you reduce 'noise' in weekly inventory purchase-order approvals across 3 planners?",
  "1. Compute an explicit baseline statistical forecast (SARIMAX / reorder point) independently first.\n"
  "2. Break human overrides into scored criteria (promo lift, seasonality, vendor risk) logged before S&OP debate.\n"
  "3. Audit forecast accuracy (WMAPE) monthly per planner vs baseline."),
 ("B08", "3 Neuroscience & Decision-Making", "Thinking in Bets — A. Duke",
  "• Resulting: judging decision quality solely by the outcome confuses skill with luck.\n"
  "• Life/markets are poker, not chess: hidden information + variance mean a great bet can still lose 30% of the time.\n"
  "• Pre-mortems & truthseeking pods expose blind spots before capital is risked.",
  "Give one example of 'resulting' in trading or business—and how to audit the decision process instead.",
  "Example: holding an oversized stock without a stop that happens to rally—good outcome, awful process.\n"
  "Audit: check position size vs max 2% risk, R:R thesis, and pre-entry invalidation trigger regardless of P&L."),
 ("B09", "4 Finance & Banking", "The Ascent of Money — N. Ferguson",
  "• Credit & fractional-reserve banking multiply money through trust and maturity transformation (short deposits, long loans).\n"
  "• Bond markets discipline sovereigns via yields; bubbles form when easy credit meets 'this time is different' euphoria.\n"
  "• Risk can be transferred via derivatives/insurance, never erased globally.",
  "Explain why bond yields rising sharply hits long-duration growth stocks and over-leveraged firms first.",
  "Higher risk-free yields raise the discount rate (DCF) on distant cash flows, compressing P/E multiples—and raise refinancing costs for firms rolling floating or maturing debt."),
 ("B10", "4 Finance & Banking", "Lords of Finance — L. Ahamed",
  "• Central banks balance liquidity vs inflation; rigid pegs (like the 1920s Gold Standard) export deflation across nations.\n"
  "• Bank runs turn illiquidity into insolvency when central banks tighten too late or withhold lender-of-last-resort cash.\n"
  "• Currency regimes shape trade imbalances and geopolitical shocks.",
  "Contrast an inflexible monetary peg with modern central-bank lender-of-last-resort policy during a panic.",
  "Rigid pegs force domestic wage/credit deflation to restore reserves (deepening recessions, as in 1929–33).\n"
  "Modern liquidity backstops stop bank runs early—at the cost of future inflation and moral hazard."),
 ("B11", "5 Propaganda & Manipulation", "Propaganda — E. Bernays",
  "• Public consent is engineered via symbols, third-party 'independent' authorities, and appealing to unspoken group desires.\n"
  "• Facts alone rarely move crowds; framing the story around identity and trusted spokespeople drives action.\n"
  "• Spot the hidden sponsor: ask who funds the expert, survey, or viral narrative.",
  "Dissect a typical 'viral industry trend' article in business media using Bernays' lens.",
  "Check: (1) what emotional desire/fear is targeted, (2) whether 'independent studies' trace back to PR/vendor funding, and (3) what action/purchase the framing nudges."),
 ("B12", "5 Propaganda & Manipulation", "The True Believer — E. Hoffer",
  "• Mass movements attract the frustrated seeking identity transformation, certainty, and a unifying enemy—not merely the poorest.\n"
  "• Fanaticism substitutes group dogma for personal responsibility; practical men build institutions, fanatics ignite causes.\n"
  "• Useful counter-check in investing/hiring: beware cult-like narratives that treat critical questions as heresy.",
  "How does a founder or investor recognize when a product narrative has crossed from strong vision into dogma?",
  "Warning signs: dissenting unit-economics questions are dismissed emotionally, failures are blamed on outsiders, and followers repeat slogans rather than cohort metrics."),
 ("B13", "6 History & Empire Cycles", "Changing World Order — R. Dalio",
  "• Empires rise and fall in ~250-year Big Cycles driven by education, productivity, debt, wealth gaps, and reserve currency power.\n"
  "• Late-cycle symptoms: huge debt + money printing, internal political polarization, and rising external great-power rivalry.\n"
  "• Reserve currencies outlast economic dominance briefly—then erode via debt monetization and geopolitical diversification.",
  "List 3 measurable indicators Dalio tracks to spot when a leading power enters Stage 5/6 late decline.",
  "1. Debt/GDP + debt monetization (central bank buying sovereign bonds at negative real rates).\n"
  "2. Internal wealth/opportunity gap & political gridlock.\n"
  "3. Declining share of global trade/education output vs rising rival."),
 ("B14", "6 History & Empire Cycles", "The Storm Before the Storm — M. Duncan",
  "• Rome's Republic broke decades before Caesar: rising inequality, elite norm-breaking (Gracchi era), and privatized armies.\n"
  "• Once institutional norms become weapons for short-term wins, both sides escalate until rules collapse.\n"
  "• Structural stress (war/conquest windfalls flowing to elites while citizens lose land) fuels populist disruption.",
  "Extract one durable governance lesson from late Republican Rome for boards and organizations.",
  "Short-term rule-bending to defeat a rival destroys long-term institutional trust; once norms break, force and power politics replace governance."),
 ("B15", "6 History & Empire Cycles", "The Guns of August — B. Tuchman",
  "• Rigid mobilization timetables (Schlieffen Plan) and 'cult of the offensive' locked Europe into WWI once crises started.\n"
  "• Leaders ignored logistics, defensive firepower, and the adversary's actual reactions.\n"
  "• Lesson: irreversible pre-committed plans without circuit breakers turn small shocks into systemic catastrophe.",
  "Connect 'rigid pre-committed plans' in 1914 to modern supply-chain or portfolio risk management.",
  "Locking annual inflexible POs or unhedged leverage assumes linear conditions; without stop-losses, staged buys, and contingency buffers, tail events force fatal cascades."),
 ("B16", "6 History & Empire Cycles", "The Second World War — A. Beevor",
  "• Industrial logistics, fuel supply, codebreaking, and alliance coordination decided WWII as much as battlefield tactics.\n"
  "• Strategic overreach (invading on multiple fronts while assuming quick collapse) destroys even tactically strong forces.\n"
  "• Adaptation under attrition favors the side that out-produces and preserves supply lines.",
  "State the core operational lesson WWII logistics teaches about scaling a fast-growing business.",
  "Tactics/sales never outrun broken supply lines: scaling headcount or demand faster than cash, capacity, and fulfillment resilience turns growth into overextension."),
 ("B17", "7 Corporate Failure", "How The Mighty Fall — J. Collins",
  "• 5 Stages: (1) Hubris born of success, (2) Undisciplined pursuit of more, (3) Denial of risk/peril, (4) Grasping for salvation, (5) Capitulation.\n"
  "• Decline starts quietly INSIDE prosperity when leaders forget WHY the core flywheel actually worked.\n"
  "• Catching Stage 2–3 early saves the firm before Stage 4 silver-bullet hires/M&A burn remaining cash.",
  "Audit a high-growth brand showing early Stage 2/3 symptoms: name 3 quantitative metrics you check immediately.",
  "1. Contribution margin & LTV/CAC trend on NEW cohorts vs early cohorts.\n"
  "2. Return on Invested Capital (ROIC) on new expansions/SKUs.\n"
  "3. Core team turnover + cash conversion cycle (DIO creep)."),
 ("B18", "7 Corporate Failure", "The Smartest Guys in the Room — McLean & Elkind",
  "• Mark-to-market accounting let Enron book 20 years of hypothetical energy profits upfront while cash burned.\n"
  "• Off-balance-sheet SPVs hid debt backed by Enron's own inflated stock; short-term stock price became the god.\n"
  "• When culture rewards cleverness over truth and silences skeptics, collapse waits only for liquidity shock.",
  "What is the #1 accounting/cash-flow divergence check from Enron to run on any company?",
  "Compare GAAP Net Income vs Operating Cash Flow (CFO) and Free Cash Flow over 8+ quarters—plus inspect off-balance-sheet guarantees and related-party entities."),
 ("B19", "8 Unemotional Ethics", "Moral Tribes — J. Greene",
  "• Two brain modes: fast tribal gut intuition ('us vs them', emotional rules) vs slower utilitarian reasoning (consequences for all).\n"
  "• Gut instincts evolved for small tribes and often misfire in complex modern trade-offs.\n"
  "• Objective decisions require 'deep pragmatism': step out of tribal outrage and compare measurable real-world outcomes.",
  "Apply Greene's 'manual mode' (consequentialist analysis) to a layoff vs across-the-board pay-cut dilemma.",
  "Evaluate measurable total harm & survival odds: runway added, survival probability of remaining 80% jobs, ability to fund fair severance, vs slow insolvency risking everyone."),
 ("B20", "8 Unemotional Ethics", "Justice — M. Sandel",
  "• Moral dilemmas clash across 3 frameworks: Utilitarianism (greatest good), Libertarianism (consent/rights), and Virtue/Fairness (desert & civic duty).\n"
  "• Knowing WHICH framework an opponent argues from stops circular arguments immediately.\n"
  "• In business policy/pricing (e.g., surge pricing), efficiency (utilitarian/market) collides with fairness/virtue norms.",
  "Explain why emergency surge pricing creates public backlash—and name the two ethical frameworks clashing.",
  "Market/utilitarian view: higher prices allocate scarce supply and incentivize more drivers/goods fast.\n"
  "Fairness/virtue view: profiting from acute distress violates civic equity and breeds long-term brand/regulatory backlash."),
]
ANSWER_CHECKLIST = (
    "Score yourself (0-3), 1 point each:\n"
    "1. First sentence IS the answer (yes / no / recommend X) - no warm-up\n"
    "2. 2-3 reasons that don't overlap and cover the main ground (MECE)\n"
    "3. At least one reason has a number, or names what would change your mind\n\n"
    "Strong shape: \"Yes - because A, B, C. The biggest risk is D; we'd know within E.\""
)

# --------------------------------------------------------------------------- CASE MATH
INDUSTRIES = ["Airline", "Hospital", "SaaS", "Bank", "Restaurant", "Telecom", "Retail", "Hotel",
              "Pharma", "Gym", "Fintech", "Auto", "Grocery", "Media", "Logistics", "Consumer brand"]
r = random


def _pct_change():
    a = r.randint(40, 400); g = r.choice([-1, 1]) * r.randint(5, 60) / 100
    b = round(a * (1 + g))
    return ("% change", f"Price went from ${a} to ${b}. % change?", (b - a) / a * 100, 0.5, 0,
            "(new − old) / old. Find 10% first, then scale.")


def _gross_margin():
    rev = r.randint(20, 900) / 10; cogs = round(rev * r.randint(25, 75) / 100, 1)
    return ("Gross margin", f"Revenue ${rev}M, COGS ${cogs}M. Gross margin %?", (rev - cogs) / rev * 100, 0.5, 0,
            "(rev − COGS) / rev. Estimate COGS/rev first, then 100 − that.")


def _ebit_margin():
    rev = r.randint(20, 200) / 10; gm = r.randint(40, 80); opex = round(rev * r.randint(20, gm - 5) / 100, 1)
    return ("EBIT margin", f"Revenue ${rev}M, gross margin {gm}%, opex ${opex}M. EBIT margin %?",
            (rev * gm / 100 - opex) / rev * 100, 0.5, 0,
            "EBIT margin = GM% − opex/revenue. Convert opex to % of revenue.")


def _cagr():
    s = r.randint(5, 80); n = r.randint(2, 5); g = r.randint(5, 40) / 100
    e = round(s * (1 + g) ** n, 1)
    return ("CAGR", f"Revenue grew from ${s}M to ${e}M in {n} years. CAGR %?", ((e / s) ** (1 / n) - 1) * 100, 1.0, 0,
            "Simple avg = (ratio−1)/n is too high; CAGR is a bit lower. 2× in 5 yrs ≈ 15%, in 3 yrs ≈ 26%, in 2 ≈ 41%.")


def _breakeven():
    fixed = r.randint(20, 500) * 1000; price = r.choice([19, 29, 39, 49, 59, 79, 89, 99, 149])
    var = round(price * r.randint(20, 70) / 100)
    return ("Break-even", f"Fixed costs ${fixed:,}, price ${price}, variable cost ${var}/unit. Break-even units?",
            fixed / (price - var), 0, 0.02, "Fixed / (price − variable cost) = fixed / contribution per unit.")


def _market_size():
    pop = r.choice([10, 20, 40, 80, 120, 330]); pen = r.choice([2, 5, 10, 15, 25, 40])
    freq = r.choice([1, 2, 4, 6, 12]); price = r.choice([5, 10, 25, 40, 60, 100])
    return ("Market size", f"{pop}M people × {pen}% buy × {freq} times/yr × ${price}. Market size in $M?",
            pop * pen / 100 * freq * price, 0, 0.02, "Multiply in the easiest order; track zeros separately.")


def _ltv():
    arpu = r.choice([20, 30, 50, 80, 100, 150]); gm = r.choice([50, 60, 70, 75, 80]); ch = r.choice([2, 3, 4, 5, 8])
    return ("LTV", f"Monthly revenue per customer ${arpu}, gross margin {gm}%, monthly churn {ch}%. LTV in $?",
            arpu * gm / 100 / (ch / 100), 0, 0.02, "LTV = monthly gross profit / monthly churn. Avg life = 1/churn months.")


def _payback():
    cac = r.choice([100, 150, 200, 300, 450, 600, 900]); arpu = r.choice([20, 30, 40, 50, 75, 100]); gm = r.choice([50, 60, 75, 80])
    return ("CAC payback", f"CAC ${cac}, monthly revenue/customer ${arpu}, gross margin {gm}%. Payback months?",
            cac / (arpu * gm / 100), 0, 0.02, "CAC / monthly gross profit per customer.")


def _price_cut():
    gm = r.choice([30, 40, 50, 60, 70]); c = r.choice([5, 10, 15, 20])
    if c >= gm: c = 5
    return ("Price cut", f"Gross margin {gm}%. Cut price {c}%. Volume increase needed to keep gross profit flat, %?",
            c / (gm - c) * 100, 1.0, 0, "Cut / (margin − cut). At 50% margin, a 10% cut needs +25% volume.")


def _perpetuity():
    cf = r.choice([2, 5, 8, 10, 12, 20, 50]); rr = r.choice([8, 9, 10, 12]); g = r.choice([2, 3, 4])
    return ("Valuation", f"Cash flow ${cf}M next year, growing {g}%/yr forever, discount rate {rr}%. Value in $M?",
            cf / ((rr - g) / 100), 0, 0.02, "Growing perpetuity = CF / (r − g).")


def _share():
    tot = r.randint(50, 900); x = r.randint(5, tot - 5)
    return ("Share", f"Segment ${x}M of total ${tot}M. Share %?", x / tot * 100, 0.5, 0,
            "Find 10% of total, count how many tens, adjust.")


def _rule72():
    g = r.choice([3, 4, 6, 8, 9, 12, 18, 24])
    return ("Doubling time", f"Growing {g}% per year. Years to double (rule of 72)?", 72 / g, 0.6, 0,
            "72 / growth rate.")


def _per_unit():
    units = r.choice([20, 40, 50, 80, 120, 250]); price = r.choice([12, 18, 25, 35, 45, 60, 85])
    rev = round(units * price / 1000, 2)
    return ("Per unit", f"Revenue ${rev}M on {units}K units. Average price per unit $?", rev * 1e6 / (units * 1000), 0, 0.02,
            "$M / K units = $ thousands per unit → move decimal: $1M/20K = $50.")


def _mix_margin():
    a = r.choice([20, 30, 40, 60, 70]); m1 = r.choice([20, 30, 40]); m2 = r.choice([50, 60, 70, 80])
    return ("Mix margin", f"{a}% of revenue at {m1}% margin, the rest at {m2}% margin. Blended margin %?",
            (a * m1 + (100 - a) * m2) / 100, 0.5, 0, "Weighted average: start at one margin, move toward the other by the mix share.")


CASE_MATH = [_pct_change, _gross_margin, _ebit_margin, _cagr, _breakeven, _market_size, _ltv,
             _payback, _price_cut, _perpetuity, _share, _rule72, _per_unit, _mix_margin]


def case_problem():
    kind, prompt, ans, abs_tol, rel_tol, method = r.choice(CASE_MATH)()
    return kind, f"[{r.choice(INDUSTRIES)}] {prompt}", ans, max(abs_tol, rel_tol * abs(ans)), method
