# FlowPair

**Less drag, or just less speed?** A private, local-first workbench for paired wind-tunnel tests on student model cars — built for **IRYS Prove & Build, Challenge 02: Open-Source Engineering & Building**.
## 🚀 Live Demo

[![Launch FlowPair](https://img.shields.io/badge/Live_Demo-Launch_FlowPair-2ea44f?style=for-the-badge&logo=vercel)](YOUR_WEBSITE_URL)

**Experience FlowPair directly in your browser.** No installation, sign-in or API key required.

🔗 **Live Application:** [Open FlowPair](https://aerodynamicsflow.vercel.app/)

FlowPair is a precision **drag-evidence console**. It separates a real design change from a change in airspeed: it normalizes force for airspeed and density, traces every decision to two CSV rows, and hands an AI reviewer only the evidence it can actually support. Pure HTML, CSS and JavaScript — no server, no account, no runtime dependency.

> **Form factor.** Challenge 02 asks participants to *“ship scalable applications.”* FlowPair is a **web application** — a static, deploy-anywhere single-page app. No change of direction was needed; this is the intended deliverable.

![FlowPair hero](media/shot-01-hero.svg)

## Architecture

One deterministic engine, three consumers. The numerical core never calls a model — AI sits on a rail beside it, so a suggestion can never overwrite a measurement.

![FlowPair architecture](media/architecture.svg)

- **`core.js`** — the shared engine (`parseCSV` + `analyze`). Strict schema → tare-correct → drag-area normalization → hold-gate → exact sign-test. Identical in the browser and in the Node CLI.
- **`ui.js` + `viz.js`** — render the report: animated wind-tunnel hero, live readout, run ledger, and the paired-saving comparison chart.
- **`triage.js`** — an on-device, example-based note classifier. No network, no model.
- **`cli.js`** — reuses `core.js` for `analyse · brief · prompt · review · ollama` (loopback-only).

## The bench, in one glance

| Surface | What it does |
|---|---|
| **Wind-tunnel hero** | A live schematic with flowing streamlines and a model car, with the case's headline numbers read out beside it. |
| **Readout** | Raw force saving, median drag-area saving and the exact sign-test p as instrument readouts. |
| **Run ledger** | One row per pair — CSV line references, CdA values, and an explicit **accept / hold** decision. |
| **Paired-saving chart** | Every accepted pair drawn twice: force-only vs normalized drag-area saving, against the target line. |
| **AI review desk** | An on-device note classifier and a railed, optional model-review route. |

## The speed trap, made visible

In the synthetic eight-pair speed trap, raw corrected force suggests a **+7.70%** saving — but the median normalized drag area actually **worsens by −0.15%**. The paired-saving chart shows why at a glance: the warm *force-only* bars stand tall while the cool *drag-area* bars sit at zero. Lower force at a lower airspeed was not a design improvement.

![The paired-saving chart](media/shot-03-chart.svg)

![The readout and run ledger](media/shot-02-readout.svg)

## Try it in under a minute

1. Open **`index.html`** in a modern browser (or the self-contained **`FlowPair-Demo.html`**). No sign-in, install, internet connection or API key is needed — fonts and code are local.
2. The **speed-trap** case loads by default: **+7.70%** apparent force saving, **−0.15%** drag-area saving, sign-test **p = 0.0078**.
3. Pick **A repeatable change** → **Load case**: all eight independent toy sessions clear the 2% target; median saving **+5.55%**, exact **p = 0.0078125**.
4. Load **Four held pairs** → use the ledger to find a speed mismatch, a changed rig, a missing row and a bad tare. AI can suggest a next check but cannot recalculate or overrule the decision. Download the brief or machine-readable results.

![The AI review desk](media/shot-04-review.svg)

All shipped data are synthetic. No production deployment, measured user adoption, physical experiments, or live Irys API use is claimed. There is no automatic publication, network request or telemetry in the web app. Do not upload confidential measurements to an outside model without permission.

## Why this exists

Teams already have spreadsheets; the costly step is explaining *which paired sessions actually support a claim*. A spreadsheet mean can hide changes in speed, the fixture or the zero offset. A free-form AI summary can cite the wrong run. FlowPair gives mechanical and software teammates one explicit decision linked to exact CSV rows, and makes ungrounded AI citations impossible to display as accepted reviews.

## Offline AI workflow

The Lab-note triage panel is a small example-based text classifier, **not** a remote LLM. Pick a pair and enter a short English note. It ranks 24 labeled phrases using binary term presence and inverse-document-frequency weighted cosine similarity, and abstains on weak or ambiguous matches and common explicit negations. Four possible suggestions: **speed, setup, tare and pairing**. It separately checks whether the cited pair has a corresponding numerical/data gate. A note can never change an observed force, an inclusion decision or the verdict. Notes are processed locally and are not in the external prompt. The 12 authored check cases produced 11 expected outcomes; the compound “mount angle and fan rpm” example should abstain but predicts speed. Small fixtures are not evidence of field accuracy.

## Optional model-assisted review

In **AI Review Desk**, download the prompt. Give it to a model of your choice (including the organizer-provided Irys interface if available to you); paste back its JSON. The prompt contains paired savings, issues and allowed references — not raw readings. The app accepts only an applicable **action ID** and **evidence ID**. It renders trusted instructions itself; the model cannot return engineering prose, revise the data or take actions. “Try an example” is a local template, not a live model response.

If you already run a local Ollama model, the optional Node CLI can request a genuine summary decision on your machine:

```bash
node cli.js ollama samples/fault.csv YOUR-INSTALLED-MODEL
```

The adapter connects **only** to loopback, has a 60 s timeout, refuses redirects, and validates the result as above. No model is bundled or downloaded. Local-model HTTP route tested with a controlled test double; actual local-model inference was not verified on the packaging machine. The engineering core does not depend on AI uptime.

## Format and calculations

One CSV row is a steady **mean measurement**, not an independent time sample. An independent pair is a separate session with one base and one changed design using the same rig and approximately matched speed. Randomize or alternate run order; record the calibration, air density, yaw, ride height, model scale, geometry and tunnel conditions separately. Do not split one long run into fake replicates.

| Column | Meaning |
|---|---|
| pair | Independent session ID, 1–24 ASCII letters/digits/-/_ |
| variant | `base` or `change` |
| setup | Shared rig/condition ID, 1–48 ASCII letters/digits/-/_; excludes the variant itself |
| speed_m_s | Airspeed in m/s (0.1–100) |
| density_kg_m3 | Air density in kg/m³ (0.5–2) |
| gross_drag_n | Time-averaged force reading, N |
| tare_n | Fixture/zero subtraction for this run at the same operating condition, N |

Keep the exact header from the samples. Header and units are deliberate: quoted commas and arbitrary spreadsheet schemas are not supported. Limit: **120 rows, 60 distinct pairs, 160 kB**. Report line numbers count the header as line 1. Ratios are computed at full precision before display.

For each valid row, drag area `CdA = 2(gross drag − tare) / (density × speed²)`, in m². No frontal area is needed, and CdA is **not** the dimensionless drag coefficient Cd. For each pair, `saving (%) = 100 × (1 − changed CdA / base CdA)`. The dashboard reports the median **paired** saving. The raw comparator uses the same accepted pairs and subtracts tare, but does not normalize for speed/density. A pair is **held** if incomplete/duplicated, if setup IDs differ, net force < 10⁻⁹ N, or symmetric relative speed difference exceeds 5%. That last cutoff is a screening policy, not a universal tunnel tolerance.

Direction is tested against the selected practical target with a two-sided exact sign test: count above/below after ignoring ties within 10⁻⁷ percentage points. `p = min(1, 2 × P[Binomial(n, ½) ≤ min(above, below)])`. Held pairs override a positive verdict; fewer than six non-ties prompt more independent data. For eligible sets, p ≤ 0.05 supports the indicated side of the target; otherwise inconclusive. This says nothing about instrument bias, Reynolds-number equivalence, full-scale behavior or causality. A nonsignificant result is not proof of no difference. Pick the target before examining data; repeated threshold hunting invalidates inferential interpretation.

## Repository layout

```
index.html · style.css · core.js · triage.js · samples.js · viz.js · ui.js · cli.js
fonts/           local typography (Space Grotesk, Hanken Grotesk, Space Mono) — no CDN
samples/         synthetic fixtures + build.py  (trap.csv · signal.csv · fault.csv)
tests/           zero-dependency Node tests + Playwright browser smoke
submission/      portal copy, evidence, handoff and checklist
media/           screenshots + architecture diagram  (SVG, generated by tools/make_shots.py)
tools/           make_shots.py — regenerates the README visuals, no browser needed
FlowPair-Demo.html   self-contained single-file build (CSS + JS + fonts inlined)
```

## Develop or reproduce

The supplied HTML, CSS and plain JavaScript are canonical sources. `core.js` is shared by browser and Node; imports/exports happen only on the local device. Pair processing is O(n), median sorting O(n log n). Each client works independently; there is no multi-tenant service or live collaboration.

- **Browser:** open `index.html`, or the self-contained `FlowPair-Demo.html`. To serve on localhost: `python -m http.server 8000 --bind 127.0.0.1`.
- **CLI (Node 20+):** `node cli.js analyse samples/trap.csv`, `node cli.js brief samples/fault.csv`, `node cli.js prompt samples/fault.csv`, `node cli.js review samples/fault.csv submission/grounded-review.json`.
- **Tests (zero external dependencies):** `node --test tests/core.test.js tests/triage.test.js`. Browser acceptance: `python tests/browser_smoke.py` (needs Python Playwright + installed Chromium, optional `CHROME_PATH`).
- **Recreate synthetic CSVs:** `python samples/build.py`. **Rebuild portable HTML:** `python bundle.py`. **Regenerate README visuals:** `python tools/make_shots.py`.
- The browser supports a custom target; the CLI intentionally uses the predeclared 2% target.
- Submission prose, a reviewer route, evaluation evidence and a GTM draft for owner publication are in `submission/`. Read `submission/HANDOFF.md` before using the portal.

## Deploy

FlowPair is pure static files — host the repository root on any static host. No build step or server is required. `vercel.json` pins clean static serving and a long font cache.

## Method and event sources

- NASA Glenn Research Center, [drag equation and reference-area convention](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/drag-equation/).
- NIST Dataplot, [Sign Test](https://itl.nist.gov/div898/software/dataplot/refman1/auxillar/signtest.htm).
- Ollama, [local generation API](https://docs.ollama.com/api/generate).
- [IRYS Presents Prove & Build](https://hack2skill.com/event/irys_hackathon/?trk=organization_guest_main-feed-card-text): optional frameworks, permitted use of other AI tools, Product Sense / Engineering / GTM evaluation. This is a standalone project; it is not an official Irys integration or endorsement.

AI assistance was used to prepare implementation, documentation and synthetic test fixtures. Human review and accurate attribution are part of the handoff. Code license: MIT.
