# FlowOps — Cold Email

This project is the FlowOperations cold email engine: lead sourcing, tool generation,
Smartlead sending, reply handling and reporting. Read `docs/FlowOps_Cold_Email_Infrastructure.pdf`
for the full picture before making changes.

> **HARD $25/DAY SPEND CAP (Neal, Dec 2), every tool, scrape and API combined: check `spend_ledger.csv` + the estimate before ANY paid step, log every cost, name the cheaper option. Full rules: SPEND CAP section below.**

## Before running anything

```bash
set -a; source ~/.config/n8n-creds/flowops-core.env; set +a
```

Every script reads credentials from the environment: `SMARTLEAD_API_KEY`, `ANTHROPIC_API_KEY`,
`OPENROUTER_API_KEY`, `APIFY_TOKEN`, and `SUPABASE_SERVICE_KEY` (used by `bulk_import.py` and
`core/signal_enricher.py`). Without this they raise `KeyError` — intended, so a stale
key is never used silently. **Never hardcode a key**; 29 were removed from source on 2026-10-20.

## Current state (2026-10-23)

- **All four contractor campaigns are stopped.** Nothing sent since Oct 5.
- Cause is **lead starvation, not breakage** — 38 untouched leads vs 315/day capacity.
- All 13 n8n workflows are active and healthy; the machine runs on an empty track.
- Lifetime: 6,173 sent, **7 human replies (0.11%)**, 2 positive, **0 calls booked**.
- 10 inboxes, 2 domains, all 100% warmup reputation. **Never pause warmup.**

## The core problem

0.11% reply rate is ~20x below the industry floor (2–3% average). This is a **copy problem**,
not a delivery problem. Do not scale volume before reply rate clears 2%.

At top-quartile conversion (1.5% booked), 300 emails/day — what the 10 inboxes already
support — produces ~4.5 meetings/day, which hits the 3–5 calls/day goal. **The target does
not require 5,000/day.**

## Open work, in order

1. ~~Reply to Ben (Codex, Sep 19).~~ Dropped (Neal, Nov 23): leads from the first launches
   (before November) are too old to chase. The master prospect doc covers November onward only.
2. ~~Wire the contractor notification.~~ **Done and verified (Nov 23).** The current tool site
   (Lovable Tool Studio, `brandable-toolbox-studio.lovable.app/t/...`) posts each submission to n8n
   `fo-toolstudio-lead` (workflow aR4U1sCh1HAuCxta, live since Nov 4), which emails the business's
   `owner_email` via Gmail with the homeowner's details (bcc raine@). Routing check passed Nov 23.
   No real homeowner submission yet. (The old `fo-tool-lead` note applied to the retired Vercel pages.)
3. **Rebuild the copy as ONE new campaign** — compliant subjects, no orphaned lines, no
   monthly-payment promise, plus a pre-send coherence check.
4. Refill the lead list (~$8.60/day of Google Maps scraping).
5. Restart at 150–200/day. Hold until reply rate clears 2%.

## Hard-won rules — do not relearn these

- **Never write to a live Smartlead sequence.** It recreates every variant even when IDs are
  passed back, re-queueing contacted leads into duplicate sends. Ship copy changes as a *new*
  campaign. Per-lead `custom_fields` are the only safe in-place edit.
- **Smartlead's reply webhook inverts fields:** `from_email` is OUR mailbox, `to_email` /
  `sl_lead_email` is the prospect.
- **Open rate is not real.** Raw ~48% is mostly security scanners — median time-to-open is 24
  seconds and there are 0 clicks on 1,610 opens. True rate is 14–18%. Judge on replies.
- **Judge replies by their text, not their speed (Nov 25).** The old "under 6 minutes = machine" rule was wrong:
  5 genuine replies came within 6 minutes (Tennessee Deckworks 1 min, booked David De La Torre 2 min). Drop
  out-of-office, auto-acknowledgements, ticket systems and bounces by content. Human replies since Nov 4: 19.
- **Never assert an absence** ("you have no booking page") from one page of evidence. Criticism
  openers produced most of our hostile replies.
- **A signal that becomes a factual claim needs real evidence**, never a keyword match.
- **Deletion filters must be allow-list narrow** — a cleanup once deleted 177 real leads because
  real contractors are named Joe.
- **Never guess email addresses** (e.g. firstname@company.com). Use only addresses published on
  the company's own site, licence record or listing. Guessed addresses came back 13% Reoon-safe
  vs 77–83% for published ones (Nov 18), wasting credits.
- **Owner-only filter removed (Neal, Nov 19).** 5 of the 7 positives replied from a generic
  inbox (e.g. tndeckworks@gmail.com). Any inbox the company publishes itself is allowed,
  including info@ and office@; prefer a named person's when one is published. Every lead still
  records `owner_evidence` (blank is fine), `source`, `source_url` and its score.
- **Google Maps leads only (Neal, Nov 19).** No YellowPages, licence lists or manufacturer
  locators. Tag every lead `source=google_maps` with its placeId. Fresh scraping is Apify
  `compass~crawler-google-places` (~$0.004/place; server-side filters +$0.001 each; $200/cycle cap,
  cycle Nov 20–Dec 19 — do NOT ask to raise it).
- **Deck and hardscape scraping resumed by Neal Nov 25; mortgage/HVAC still paused.** Cheapest-first:
  mine already-paid Apify datasets before any new run (Nov 25 mined 537 deck + 248 hardscape leads for $0).
- **SCRAPING PAUSED (Neal, Nov 23)** — superseded for deck/hardscape by the line above. After the Nov 23
  deck scrape, launch NO Apify runs until Neal says to resume. Apify cycle was ~$165 of $200 (98% our Google Maps actor). Leads are sized to
  last to Nov 30: deck 75/day, W1-B hardscape 15/day, W2 mortgage 20/day. If deck runs short, lower
  its daily cap rather than scrape. Next scrape needs a cheaper method (half of each search was
  already-scraped places).
- **The winning recipe (Nov 4–14, all positives). Restored Nov 21 — do not drift. No filter may
  be added that did not exist then without Neal's say-so.**
  - **Leads:** Google Maps "deck builder" + "deck contractor" in affluent counties. No star/review minimum (Claude's 4.3/20 filter removed by Neal, Nov 30), real site, no chain/supplier/franchise. **Do not require "deck" in the homepage
    title, and do not restrict Apify to the "deck builder" category** — the winning deck pool was
    only ~60% Google "Deck builder"; ~40% were general contractors, construction and fence
    companies that build decks (positives G&J General Contractors, MAC Home Pros). Rule: category
    "Deck builder" passes; other contractor categories pass if their own site mentions decks ≥2×;
    drop painters, pressure washers, handymen, siding/roofing-first, stain/repair-only shops.
  - **Email 1 is a MIX, not one email.** Deck Nov 4–14 positives per sends: "price shoppers"
    2/281, "quick question" 1/35, "two homeowners" 1/17, "I'm just wondering" 1/~15. New deck
    leads get 40% price shoppers + 20% each of the other three, word for word
    (`scripts/pipeline/build_w.py`, variants J/Q/W/T; W uses the deck-project-planner tool).
  - **Email 2:** "Bumping this up. Want me to send the deck designer over? It takes about a
    minute to try." No link. The Nov 13 rewrite that put the link in Email 2 killed replies.
  - **Email 3:** the breakup with the link.
  - **Deck campaign 4336994:** 150 new leads/day (Neal, Nov 21), send window 8 AM–1 PM Central.
- **Branding is ALWAYS on (Neal, Nov 23).** Every new tool_prospects row now queues a branding job
  automatically (DB trigger `tool_prospects_always_enrich`), however it's inserted. Root cause of
  the Nov 9–23 gap: our uploads inserted rows with raw SQL, which skipped the import API's job queue,
  so ~2,700 pages had no logo/colors. Worker: cron `tool-branding-enrichment` every minute →
  `/api/public/enrich`, now 20 per run. Never remove the trigger.
- **Per-company offer + price range (Neal, Nov 23):** each tool must show that company's own services/
  materials and a price range for that company — published prices from their site when they exist,
  otherwise a local-market estimate labelled as such. Never present an estimate as their own prices.
- **Campaign Guard (Nov 23):** n8n workflow `TaS4QljV4fLfDMd7` checks all 10 sending campaigns every
  5 min and auto-restores status, schedule (cap/window/days) and inboxes from n8n data table
  `fo_campaign_expected` (`RUfMOReEhaXEjPN2`), alerting #cold-email; alerts on lead drops/new campaigns.
  **Before changing any cap/window/status, update that table first** or the guard reverts it. Built
  after another team's agent (GrokBot/Angel via Cursor) proposed holding our queued leads.
  Smartlead gateway `vLADM6PiJ14ItZsv` stays unpublished except while we use it.
- **Inbox disconnect alarm (Nov 25).** Campaign Guard `TaS4QljV4fLfDMd7` (every 30 min) checks all 20 cold-email
  inboxes for SMTP/IMAP failure, suspension, or warmup blocked/off; calls Smartlead
  `POST /email-accounts/reconnect-failed-email-accounts`; DMs Raine Macaraeg (Brutus bot, U0C78GKR5NF; Neal, Nov 25) on a new problem, every 2h
  while unresolved, and when fixed. Password changes caused the Nov 16–17 disconnects: never change a sending inbox's
  password without reconnecting it the same day.
- **Every emailed tool link must load (Nov 25).** DB trigger `tool_prospects_ensure_niche_tools` gives every
  page its niche's full tool set on insert/update; never remove it. Before Nov 25, 30 W3 Hardscape planner links
  and up to 42 early W3 Deck planner links showed "Tool not found" (incl. positive G&J). After any upload, test
  every emailed tool type, not just one, and tell Neal immediately about anything a prospect may have hit.
- **Inbox sender names are locked (Nov 25).** Re-signing an inbox into Smartlead with Google (e.g. after the
  Nov 16 password change) copies the Google account's name into `from_name` — that is how Priya Iyer became
  "Priya Shah", Ashley Park "Ashley Morgan", Roddy Hayes "Roddy Gulag", Mason Reed "Mason Johnson" and John Carter
  "John Smith", so emails said one name and signed another. The Nov 4–14 names (proven from From headers in
  prospect replies) were restored, and Inbox Limit Guard `t0sU6Afy2tjycbRc` now restores every inbox's name and
  signature (`<div>Name</div><div>FlowOperations</div>`) 5x daily. carly@ stays "Marly Thakkar" (Neal's call). To
  rename an inbox, edit the guard's NAMES list first. Renaming the Google Workspace users to match stops the drift at source.
- **Mix follows positives.** Deck gets the biggest share of new leads; HVAC the smallest.
- **Dedupe by company name and phone too**, not just email/domain — a different address at a
  company we already emailed is still a repeat.
- **Reoon keep rule:** safe + catch_all + role_account; drop unknown, invalid, disabled.
- **Scan every lead after an upload**, never a sample. A 25-lead sample once passed while 1,275
  were broken.
- **Model calls go in n8n HTTP nodes**, not Code nodes — 60s limit kills them silently.
- **Check `campaign_lead_stats.notStarted` before judging performance.** A dry list looks
  identical to a paused campaign in reports.

## COPY + SUBJECT TEST (Neal, Dec 2) — applies to every T16 day from Dec 2
- **Both copies follow Neal's 5 rules** (his own diction; first line = a real observation of their work / reviews / customers;
  a sender reflection right after; a niche pain line that follows from the first line; the offer line alludes to their desire).
  Copy A ends "Open to a short call about ...?"; Copy B offers their own branded tool ("I built a free <tool> for <Co>. ...")
  and ends "Want me to send it over?" (no link in Email 1). Observation source order (Neal, Dec 2): customer reviews first (Google reviews in our already-paid Apify data, then Trustpilot, Yelp, Houzz, Angi, BBB, Facebook, Nextdoor, HomeAdvisor, Thumbtack, Porch via free page fetches), then a fact from their own site. Pain-point opening only when none of those exist, never a claim about them.
  Dec 2 examples + sources: https://claude.ai/artifact/SHEvDKJk9hx45ktQBJBWRm (helpers: scratchpad copyA/openings.py, copyB/b_open.py).
- **Subject-line test:** every cell rotates three subjects evenly (custom field p_subject + subject_test):
  "that <their project>" (lowercase, taken from the opening's detail; fallback leads get the company subject),
  "new jobs for <Company>", and "quick question" (control). Evidence (Nov 4-Dec 1, 2,300+ first emails): "that <project>"
  43% likely-human opens vs 14% for "price shoppers"; "new jobs/clients for <company>" had the best positive rate (2/296).
  Attached teardowns (Pipeline, Leadbird, Invictus, Callbox) only agree on short, lowercase, specific; none had A/B data.
  The 7 AM / 5 PM report shows opens + replies per subject ("Subject test" line). Judge winners on replies, then human opens.
- **Old follow-up drip (Neal, Dec 2):** W3 Deck 4336994, W3 Hardscape 4336993, W1-B 4315256 ACTIVE again for follow-ups only.
  480 released Dec 2; 919 paused in queue, released daily to fill inbox capacity (620/day total minus 104 new T16 minus T16 follow-ups minus 20 margin; Neal Dec 2) by scheduled task trig_01CMtZNtzmaCcxmK3gc4ie9F
  (scripts/t16/drip.py + followup_drip.json). 176 never-emailed W1-B leads and all held leads stay PAUSED.

- **Master Leads daily (Neal, Dec 2):** doc https://claude.ai/artifact/UxwTS5wWKXbb2ZVNz7rrnc is updated daily and its PDF sent at 9 AM Manila (8:40 PHT start) to Neal by DM and to #cold-email tagging Neal (scripts/master_leads/send.sh, scheduled task "Master Leads daily update + Slack"). This is Neal's explicit exception to the two-posts-a-day rule for #cold-email. The same run has Brutus DM Neal the day's positives + hot list with the PDF (Neal, Dec 2; this replaced a Neal-to-Raine DM, which is stopped).

- **Apollo deck sourcing (Neal, Dec 2):** when the keyword-tag search runs dry, use the people search with q_keywords "deck" (company name contains deck), same owner titles (owner, co-owner, founder, president, ceo, principal), 1-25 staff, verified emails. Searching is free; only unlocks cost. Neal rejected wider titles (GM/partner/managing member), 1-50 staff, and Trex/TimberTech/Azek or porch/pergola searches: don't use them. ~122 never-emailed deck-named companies existed on Dec 2.

- **Deck group widened (Neal, Dec 2):** deck builders, landscapers and pool builders are the same backyard buyer, so the Deck test group (both sources) now also takes landscapers and pool builders; Hardscape stays patio/paver/retaining-wall installers (a company goes to one group: patio/paver/wall-first = Hardscape, otherwise Deck). Copy and Copy B tool follow the company's own work: deck builders get the deck designer, landscapers/pool builders get the backyard visualizer. Apollo (same owner titles, 1-25 staff, verified): ~12,000 landscaping and ~700 pool-builder owners on Dec 2. Apify: already-paid datasets only (cycle over cap).

- **Hardscape widened + budget shift (Neal, Dec 5: "do both").** Apollo's hardscape-first owners are nearly used up (Dec 6 top-up: 17 usable of 30 unlocks after free pre-screening; most real paver owners already emailed). Hardscape now takes any residential company whose own site advertises hardscape as a primary service (patios, pavers, retaining walls, outdoor kitchens/fire pits, >=2 mentions on home/services pages) and is not deck- or pool-first: landscape design-build firms listing hardscape, decorative/stamped-concrete patio installers, residential masonry doing patios/walls, outdoor-living builders. Still out: suppliers, manufacturers, stores, engineers, commercial/highway-first, repair/cleaning/sealing-only, lawn-maintenance-only; deck/pool/planting-first landscapers stay in Deck. Budget shift: screen on free Apollo data + the site before unlocking; when a cell's yield falls below ~1 usable per 3 credits, stop and spend the rest on a next-day RESERVE in the niches that still yield (GC, home services, deck), stored in dec<N+1>/reserve_<niche>.json and used first. FILL RULE (Neal, Dec 5): every campaign is filled to 18; a short campaign sends what it has and the others are never cut to match (replaces "equal split = smallest cell").

- **Home Services widened (Neal, Dec 3):** hs also takes roofing contractors and more HVAC/plumbing (subtrades, not measured separately; never in Deck). Their Copy B tool must come from owner research, not a default estimator; until Neal approves it, new roofing/HVAC/plumbing leads go to hs Copy A only. **Superseded (Neal, Dec 4):** hs Copy B is FlowScore (a site scan, not a trade estimator), so roofing/HVAC/plumbing may go to hs Copy B too.

- **Capacity (Neal, Dec 4: "maximize the sending capacity"):** 18 sending inboxes = 570/day → 18 new leads per T16 campaign (288 first emails) + ~282 follow-ups. Dec 4 topped up 11→18 per campaign with Reoon free credits.
- **Tool link domain = flowoperationsgroup.com (Dec 4).** brandable-toolbox-studio.lovable.app/t/... now 301s to flowoperationsgroup.com/t/... (same paths). Dec 4: every unsent lead's custom fields in T16 + 4336994/4336993/4315256 were switched to the new domain directly (no redirect). New links must use https://flowoperationsgroup.com/t/<tool>/<slug>. Never use getflowoperations.com (SURBL-listed sending domain) for links. flowoperationsgroup.com: no MX, SURBL clean, Spamhaus clean (team check).
- **Weekends + COMPLETED trap (Dec 4):** we send all 7 days (every campaign's days = 0-6; every daily task runs Sat/Sun). Smartlead auto-marks a campaign COMPLETED when the evening hold leaves no active leads; released follow-ups then never send (4315256 sent 0 on Dec 3). The morning release task re-STARTs any COMPLETED old/T16 campaign after releasing; never-emailed leads stay PAUSED.
- **Fill capacity (Neal, Dec 4 night: "maximize the inbox").** Sent only 391/395/395 on Dec 2-4 against 570. Cause: released old follow-ups sat unsent because old hardscape 4336993 (9 inboxes) only sent 13:00-16:30 CT (released 186, sent 32 on Dec 4; 227 -> 45 on Dec 3) and old deck/W1-B stopped at 13:00. Inbox caps (sum 590) were never the limit. Fix: all three old campaigns now send 08:00-16:30 CT, all 7 days, and the morning release (trig_01CMtZNtzmaCcxmK3gc4ie9F) releases min(F, 570 - F) - T16 follow-ups due (Neal, Dec 4 night: "50/50 BUT WITH THE INBOX MAXIMIZED": ~285 first emails + ~285 follow-ups every day; a day without a full first-email batch is a failure, never a reason to send less). fo_campaign_expected was synced to the live settings Dec 5 (all 10 rows; Mortgage/Wealth/W1 A/HVAC = PAUSED; tryflow inboxes removed).
- **50/50 rule (Neal, Dec 2):** every day half the sends are first emails, half follow-ups. Capacity 620/day → 19 new leads per T16 campaign (304 first emails) from Dec 4; Dec 3 = 192 + 192. Morning task trig_01CMtZNtzmaCcxmK3gc4ie9F releases exactly (first emails − T16 follow-ups due) old follow-ups that are due that day (scripts/t16/drip.py); evening task trig_01AhjeibZg67s5n33VZFZ1BN pauses anything unsent back into the queue (drip_evening.py). Daily build (9:13 AM CT) writes dec<N>/READY_day<N>_upload.json; daily upload at 3:37 PM CT.

- **Inbox placement (Dec 4).** Clean Gmail seed tests: tryflowoperations.com spam 3/3, flowopsleadgen.com spam 2/2 (roddy@, john@), flowoperations.org spam 1/1 (priya@), flowoperationsteam.com inbox 1/1 (all with open tracking ON). **After tracking OFF (Dec 4, real Manila-tz campaign sends): flowoperationsteam 2/2 inbox, getflowoperations 3/4, meetflowoperations 2/2, flowopsleadgen 3/3 (john@ x2, roddy@ x1), flowoperations.org 2 Gmail inbox + 1 Outlook junk, tryflowoperations 0/1.** Tracking-on 6/7 spam vs tracking-off 12/14 inbox on the kept domains: the shared pixel was the main cause. tryflowoperations.com went to SPAM even with tracking off (neal@ -> fresh Gmail, Dec 4): the domain itself is burned; keep both tryflow inboxes off cold sending. Seed campaigns 4762426-4762430 (Manila tz, one sender each); Smartlead skips an address already in another campaign unless ignore_duplicate_leads_in_other_campaign=false. neal@ + nealthakkar@tryflowoperations.com are OFF cold sending for good (warmup on; excluded in repart.py and the hourly watchdog). roddy@flowopsleadgen.com passed a tracking-off test and is BACK on cold sending (Neal, Dec 4): attached to T16 deck|apollo|B, hardscape|apollo|A/B, hs|apify|B, hs|apollo|B; 18 sending inboxes. Gateway SPAM_INBOXES still lists it, which only permits detaching it. Any inbox may be detached from seed campaigns 4762109-4762114/4762426-4762430. **Open tracking is OFF on every campaign (Neal, Dec 4; all 62 verified Dec 5, open + click off. Gateway allows POST /campaigns/{id}/settings with body exactly {track_settings:[DONT_...]} on ANY campaign, nothing else. `scripts/t16/tracking_guard.py` enforces it every morning release and every hourly watchdog run; seedsend.py used the invalid value DONT_TRACK_EMAIL_OPEN until Dec 5)**: the pixel used Smartlead's shared tracking domain (no custom_tracking_domain). Keep it off on every new campaign; judge on replies only. Seed test campaigns 4762109-4762114 (one sender each, max 10 new/day); one sender domain per seed address, never a burst to one inbox. **Send seed/placement tests with `POST /campaigns/{id}/send-test-email` {leadId, sequenceNumber:1, selectedEmailAccountId, customEmailAddress}: it sends immediately (Dec 4: the campaign scheduler stalled for 50+ min late in the CT day). For a real campaign-path test, use a seed campaign set to timezone Asia/Manila 00:00-23:59 (Dec 4: sent within ~1 min; America/Chicago stalled late in the CT day). Never wait on the scheduler for a test; if anything Neal asks for hasn't happened within ~5 min, switch method instead of waiting.**

- **Deliverability monitoring (Neal, Dec 4).** Daily task trig_014iZUKMWNYGcJoaHMcEbR5U (9:23 AM Manila) runs `scripts/deliverability/`: `dnscheck.py` (SPF/DKIM/DMARC + Spamhaus DBL/SURBL/URIBL via dns.google, allowed in this environment), `health.py` (inbox connection, warmup reputation/spam, 7-day sends/bounces/replies per domain), and `seedsend.py send` (option A: one real campaign email per FRESH seed address the team gives us, one sending domain per seed, team reports inbox/spam/junk; log in seeds.csv, never reuse a seed). Report goes to Neal in the session. The daily upload task runs `spamcheck.py` on the READY file first (BLOCK = fix before upload). **Dec 4 finding: flowoperationsteam.com, getflowoperations.com and meetflowoperations.com are listed on SURBL's ABUSE list (127.0.0.64; control test.surbl.org confirmed the lookup works); flowopsleadgen.com, flowoperations.org and tryflowoperations.com are clean on SURBL. Spamhaus DBL refuses lookups via dns.google (its test entry comes back unlisted), so Spamhaus is UNVERIFIED, never "clean".** SURBL is a link/domain list mainly used by SpamAssassin-type filters (corporate gateways, many hosts), so it can hurt Outlook/business inboxes even while Gmail tests pass.

## SPEND CAP (Neal, Dec 2) — HARD LIMIT, applies to every session
- **$25 per day (Central time) across EVERYTHING combined:** Apify, Apollo credits, Reoon, Lovable credits, any API or tool.
  Apollo credits count at the plan rate ($65 / 2,530 = $0.026 per credit). Prepaid credits still count.
- Before any paid action: add today's spend so far (ledger `spend_ledger.csv`) + the new action's estimate. If it would pass $25,
  do NOT run it; do the rest tomorrow or ask Neal. Never split a job to sneak under the cap.
- After every paid action, append a row to `spend_ledger.csv` (date_ct, service, category, what, units, unit_label, usd, external_id — the external_id is what the Budget tab sync uses, so never reuse one).
- **Every time money is spent, offer the cheaper alternative if one exists that keeps the same quality** (e.g. unfiltered
  Apify scrape + filter locally instead of paid filters; mine already-paid datasets first; excludeCids so known places are free;
  dedupe before unlocking Apollo; Reoon only the emails that survive dedupe). If there is none, say so in one line.
- Nov 22-23 lesson: paid Apify filters ($0.001 each per place) made places cost $0.007 instead of $0.003. Filter locally.

## MICRO SAAS TOOL RULES (Neal, Dec 2) — absolute, for every niche
1. **A tool must solve a deep, burning pain of the owner that the VOC proves.** Naming the pain from our research is enough; a verbatim owner quote is not required (Neal, Dec 3). Pains per niche: `docs/voc/VOC_owner_pains_dec3.md`. Tools must actually work (no mock demos; Neal, Dec 3).
2. **A tool must be part of a lead-generation strategy.** It goes on the owner's landing page and becomes more valuable the more
   leads we send. Outreach: "Here's your <tool>. I'd love to get on a call to show you how to integrate it." Call pitch: we
   generate 30+ qualified estimates a month; the tool handles that volume (e.g. hardscape 3D estimator filters tire kickers so
   they only drive to real jobs). Every proposed tool states its VOC pain and this bridge.

## NEW STRATEGY (Neal, Nov 30) — supersedes the winning-period setup below
- ALL campaigns PAUSED Nov 30 ~09:47 UTC (4585882, 4336994, 4336993, 4315253-6). Warmup untouched. Campaign Guard stays unpublished.
- Test: 3 variables, equal split across every cell: lead source (Apify Google Maps / Apollo) x niche (Hardscape, Deck,
  General Contractors, Broad Home Services incl. commercial cleaning) x copy (A = ask for a call, B = offer their own tool).
  Neal wants source and niche separable, so each niche is sourced from BOTH Apify and Apollo (16 equal cells).
- Apollo: separate FlowOps Apollo account (never Eesha's), same method as Eesha's Batch 1 (verified emails only, one person
  per company, owner titles first). Reoon keep rule is the SAME for both sources: safe + catch_all (Neal, Dec 1), so source comparison is fair.
- Equal testing is enforced at UPLOAD: each day every one of the 16 groups gets the same number of new leads = the smallest group's available count; surplus stays queued. Apollo credits shift toward niches that are behind (deck yields ~38% usable per unlock vs ~80% for others). Neal buys the cheapest monthly plan; never buy credits without his OK.
- Personal line for every lead where one can be found; otherwise SEND ANYWAY with a generic fallback line (Neal: don't waste credits).
- Copy A (call): personal line (their website project or a real Google review), niche pain line, then
  "We build AI-powered marketing systems ... We've generated over $20M in jobs for our clients." (Neal: proven, keep).
  No link in Email 1; booking link only after a yes.
- Copy B (tool): same personal line + pain question, free tool offer, "Want me to send it over?". No link in Email 1.
  Email 2 carries the link to their own branded tool (Neal's call), says why it fixes the pain we named and how it is
  built for their business. Keep proven lines ("It takes about a minute to try").
- GC and Broad Home Services hooks come ONLY from researched owner pain (docs/voc/VOC_owner_gc_homeservices.md).
  Commercial cleaning needs a new tool for Copy B.
- **Apify is shared (Dec 1 lesson):** other team sessions run actors on the same account via MCP (Nov 30: Instagram, FB ads, realtor scrapers ~$11). ALWAYS re-read /users/me/limits immediately before launching any run, never rely on an earlier balance. Dec 1 GC/home-services scrape: 10,067 places for $20.15, which pushed the cycle to $209.71 (over the $200 cap) because the balance had dropped since it was last read.
- **T16 LAUNCHED Dec 1 (~07:10 UTC), first sends 8 AM CT.** 16 campaigns "T16 · <Niche> · <Source> · <A Call|B Tool> (Dec 1)":
  deck apify A/B 4730021/4730029, deck apollo A/B 4730023/4730034, hardscape apify A/B 4730024/4730019, hardscape apollo A/B 4730025/4730031,
  gc apify A/B 4730026/4730032, gc apollo A/B 4730027/4730022, hs apify A/B 4730020/4730028, hs apollo A/B 4730030/4730033.
  Day 1 = exactly 13 leads per niche per source (A 7/B 6 alternating) = 26/niche, 104 total. All 20 inboxes on every campaign,
  7 days 8-13 CT, cap 7/day, Email 2 after 5 days, stop on reply, 100% follow-up. Per-lead bodies in custom fields p_subject/p_body/e2_body.
  Smartlead gateway ALLOW list now includes 4730019-4730034. Held deck leads (old 4336994) can NOT be re-uploaded (Smartlead refuses).
  BEFORE Dec 6 (Copy B Email 2): build tools gc-project-planner, cleaning-cost-estimator, house-cleaning-estimator, plumbing-estimator
  in Tool Studio (rows already in tool_prospects) and test every B link; deck/backyard/hvac links verified loading Dec 1.
- Find a first name for as many leads as possible (site About/Team pages, Google review replies, licence records).

## WINNING-PERIOD SCRAPING RESTORED (Neal, Nov 30) — overrides the Nov 26 lead supply system below
- Source Google Maps; scraper compass (`compass~crawler-google-places`); deck phrases "deck builder" + "deck contractor" only;
  hardscape phrases "hardscaping contractor" + "paver patio contractor" (what Nov 3-5 actually used); areas = the ORIGINAL
  48 deck / 51 hardscape counties (list: `early_inputs.json` / the Oct 31-Nov 5 compass runs); NO star or review minimum;
  random sending order (no best-first). Filters: real website, no chains/suppliers/franchises, "Deck builder" category or
  other contractor categories whose own site shows deck work; published emails only; Reoon keep safe/catch-all/role.
- First source = the already-paid Oct 31-Nov 5 winning datasets ($0): 1,942 deck + 2,552 hardscape places never emailed (Nov 30).
- The daily santamaria scrape task (trig_01Aupstn56QqERvg1DFDoXVs) is DISABLED. Do not re-enable without Neal.
- Hardscape W1-B Email 1 must open with a real Google review quote (as Bill's did); never the "X stars across Y reviews" fallback.
- Mortgage AND Wealth removed completely (Neal, Nov 30): pause 4327390, 4452197, 4327600 incl. follow-ups.
  Campaign Guard TaS4QljV4fLfDMd7 was UNPUBLISHED Nov 30 so it can't re-activate them. Before re-publishing it, set
  fo_campaign_expected rows 3, 4, 7 to status PAUSED (no MCP row-update tool: use a temp workflow).
- Live settings set Nov 30 (Neal): W3 Deck 125 new/day (top of the winning range), ALL 7 DAYS (Neal: send weekends too),
  8 AM-1 PM CT; W1-B Hardscape 58/day (the winning batch size), all 7 days, 8 AM-1 PM CT. All 177 queued W1-B leads got a
  real 5-star Google review quote as personal_line (compass reviews, $1.27) — no star-count fallbacks left;
  W2 Mortgage + W2 Wealth PAUSED. fo_campaign_expected still shows the OLD values (rows 1, 2, 3, 7): update them before
  re-publishing Campaign Guard. Deck had 0 sendable leads Nov 27-30 (priority drip in n8n stopped): 230 random held leads
  released Nov 30; 449 more held leads have winning copy + Google Maps (reserve); 99 held are YellowPages/old copy: never release.
- Deck Email 1 (Neal, Nov 30): 80% the exact no-personal-line winning mix; 20% the Nov 4-14 personal-line version
  ("saw ... on your website" / "saw X's review ..."), subject "that <project>" (build_w.py variant S).

## Lead supply system (Nov 26) — scrape daily, never pay twice, warn early

Goal (Neal, Nov 26): deck ≥ 100 new leads/day; hardscape ≥ 7 days runway at 20/day. Google Maps only; filters unchanged.

- **Actor:** Apify `santamaria-automations~google-maps-scraper` ($1/1,000 places, no filter surcharge, same data
  as compass — tested Nov 26). Run via `scripts/pipeline/lead_supply.py` (`budget`, `scrape <dir>`, `prep_retry <dir>`,
  `screen <dir> <idx.json> <dnc.json>`). Apify calls go through this cloud environment's proxy credential; the n8n
  Apify credentials are all dead (401), so scraping runs in a Claude session, not n8n.
- **Never pay for a known place:** every run passes `excludeCids` = every CID we have ever scraped. Tested Nov 26:
  excluded places are skipped and **not charged**; the actor returns deeper, unseen places instead. Registry =
  Apify KV store `fo-lead-supply` (`Ca6Cu8iAJ7xQuGtFv`), record `registry.gz` (37,890 CIDs backfilled from all 215
  past Maps datasets); `areas` = county queues (unsearched counties bordering ≥2 searched ones; picks steer to the
  best usable-per-$ states); `unreadable` = sites that failed to load, retried weekly.
- **Budget:** keep $2 buffer; spend up to 30% of what's left per day (front-loaded), never less than the even pace;
  deck 85% / hardscape 15%. Cycle Nov 20 – Dec 19 23:59 UTC (resets Dec 20). Never ask to raise the $200 cap.
- **Deck phrases:** "deck builder", "deck contractor", "deck company", "deck installer" (last two added Nov 26;
  drop one if its usable-per-$ in `fo_searched_areas` is clearly worse). Hardscape: "hardscape contractor", "paver installer".
- **Logs:** n8n tables `fo_searched_areas` (`F4mK2FUDjD5JT9zD`, yield per area and per phrase) and
  `fo_lead_supply_daily` (`G3PFAg0N8V61rLAS`), via webhook `fo-supply-log-7q2k` (workflow `PCWEuLZwLlSr9ZhJ`).
- **Forecast:** workflow `wH2P6UQDC3Mg4Dwp` (4:40 PM CT) posts queue runway, scrape rate and Apify $ left to
  fo_ce_events → Evening report; a WARNING line when deck runway < 7 days or supply won't cover the cap to the reset.
- **Areas:** first ring (unsearched counties bordering ≥2 searched), then second ring (≥1), then re-searches of the
  best counties (exclusion makes Google return deeper, unseen places). Picks sized by observed cost per county.
- **Reoon:** `lead_supply.py verify` via n8n webhook `EWA6SgxsdzJUjXa8` (publish only while verifying; credential
  "Reoon API Key"). Uses only today's remaining DAILY credits minus 5 (never instant credits), oldest pending first,
  deck best-first; writes `READY_GM_<DATE>_*.json` (safe + catch_all + role_account) for the standard upload.
- **Daily run:** scheduled task `trig_01Aupstn56QqERvg1DFDoXVs` (5:23 AM CT, this session): scrape → dedupe → screen →
  verify → tell Neal and ask for his go before uploading. One paid scrape per day (`areas.last_scrape` guard).
- **Nov 26 first run:** $2.80 for 3,157 new places (0 known returned) → 114 deck + 79 hardscape usable
  (~63 deck / ~79 hardscape usable per $). Usable per $ by deck phrase: builder 57, contractor 54, company 61, installer 52.
- **Cross-niche deck screen (Nov 27):** `screen` also checks every hardscape place against the unchanged deck rule; a place
  goes to one campaign only (deck wins), and "pool deck"/"deck removal" mentions don't count. One-off on already-paid places
  (Nov 27): 2,900 hardscape + 90 fence/pool/roofing places → 28 new deck leads for $0 (mostly landscapers that build decks).
- **Facebook email lookup:** off — facebook.com serves an error page to our fetcher (Nov 26).
- **After the Apify budget runs out:** Google Places API free tier is the planned fallback (see Neal's notes; needs a
  Google Cloud project + key from Neal). Until then: lower the deck cap rather than buy outside Google Maps.

## Where things live

| Resource | Location |
|---|---|
| Tool pages (live) | `flowops-assets.vercel.app/tools/{slug}` |
| Tool page source | `github.com/NealFlowOperations1993/flowops-assets` |
| This repo | `github.com/NealFlowOperations1993/flowops-ops` |
| Master leads (33,132) | Apify dataset `cMhQiJNz6imqqTNOb` |
| Automations | `exaltisgroup.app.n8n.cloud` — 13 workflows |
| Reporting | Slack `#cold-email` (`C0BRH7PBC14`) |
| Post to Slack | `POST n8n /webhook/fo-brutus-report {"text":"..."}` |
| Send a file to Slack | `POST n8n /webhook/slack-send-file-v2-6d2e9f` (multipart) |

## Campaigns

| ID | Name | Status |
|---|---|---|
| 3842105 | Hardscaping | COMPLETED |
| 3845617 | Deck Builders | PAUSED (356 leads left) |
| 3863467 | Hardscape v2 | PAUSED (37 leads left) |
| 3848711 | Outdoor Living | COMPLETED |

## Deploying tool pages

```bash
cd ~/Desktop/flowops-assets && npx vercel@latest deploy --prod --yes
```

Vercel auto-deploy on push is **not yet wired** — the Vercel account has no GitHub Login
Connection (add at vercel.com/account/login-connections). Project is owned by the team
`flow-operations`, not the personal account.
- **Inbox starvation (Dec 1):** with all 20 inboxes on all 16 T16 campaigns (same schedule), Smartlead sent only from the 7 lowest-ID inboxes
  (neal@/carly/john/mason/roddy@flowopsleadgen, nealt/ashley@flowoperations.org), one each per ~35-40 min burst; the other 13 sent 0.
  Fix: spread inboxes across campaigns (never remove an inbox from a campaign where it already emailed a lead — follow-up threading).
  Gateway vLADM6PiJ14ItZsv now allows ONE delete: detaching inboxes from T16 campaigns. Send window moved to 08:00-15:00 CT (Neal, Dec 1).
  Hourly watchdog scheduled task trig_01CBTJ18tyT43HnQRYveQVsA (8:17 AM-3:17 PM CT) checks and fixes this automatically. Helpers: scripts/t16/.
