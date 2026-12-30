# FlowPair | Portal-ready copy
Use only the fields the live portal actually asks for. These are alternative lengths, not extra requirements.

**Project title:** FlowPair: a paired-run evidence desk for model-car wind tunnels

**Track:** Challenge 02 — Open-Source Engineering & Building

**One line:** Did the model really reduce drag, or was the fan running slower? FlowPair separates a design change from a change in test conditions.

**Problem / user:** Student vehicle teams often compare two mean force readings after changing bodywork. A lower force can come from lower airspeed, changed fixture drag, or an unmatched session. A spreadsheet trendline does not say which pair to trust or repeat. The immediate user is the test lead deciding whether a model-car modification merits another tunnel session.

**Solution / implementation:** FlowPair is a local-first, single-page instrument: a dark aerodynamic console with a live wind-tunnel schematic, custom typography and a paired-saving chart, all in plain HTML/CSS/JavaScript with no runtime dependency, server or account. It subtracts each run’s tare, converts force to drag area, and compares baseline/change pairs against a practical threshold. Every result cites the CSV rows. Invalid pairs are held rather than silently dropped. A paired-saving chart draws force-only versus normalized drag-area saving per pair, making the speed trap visible at a glance. An on-device text classifier maps English bench notes to four review categories or abstains; it reports separately whether measured evidence corroborates the note. An optional model review accepts only applicable action/citation pairs. The optional Ollama adapter uses localhost; the numerical result stays deterministic.

**Evidence / demo:** In a synthetic eight-pair speed trap, raw corrected force suggests a 7.70% saving while median normalized drag area actually worsens by 0.15% — shown side by side on the paired-saving chart. In a second synthetic case the normalized saving is 5.55%; a third catches four held pairs (speed mismatch, changed rig, missing row, bad tare). Fifteen automated test groups pass, plus a browser acceptance pass covering load, import, paste, hold references, positive/negative AI review and three exports. The small note classifier matches 11 of 12 authored reference outcomes; one two-issue note was misclassified rather than deferred. The runnable demo, CSV fixtures, source, test log and walkthrough are included. These are software checks, not physical wind-tunnel results.

**Differentiation:** Spreadsheet calculations, generic AI chat and a hand-marked lab log are useful separately. Here every computed decision has a reconstructible pair and source rows. Free-text observations are kept separate from numeric evidence, and a generated review can suggest an action but cannot rewrite an experiment.

**Who starts / how to reach them:** Model-car aero students, faculty lab demonstrators and student motorsport test leads. First pilot: give two independent teams the speed-trap CSV, then one of their own paired sessions. Ask whether they identify the confound, how long the audit takes versus their usual spreadsheet, and whether they can reconstruct the exclusion from the source rows. Publish an anonymous example only with permission. No existing adoption or market-size estimate is claimed.

**Technology and limits:** HTML/CSS/JavaScript, no runtime dependencies; optional Node CLI / local Ollama. Computational work runs on the reviewer’s device, not a shared service. Maximum 60 pairs per audit by design. The test assumes independent matched sessions; it does not model instrument error, tunnel blockage or full-scale race-car performance. No verified Irys-vs-other-provider comparison or real user traction is claimed.

**AI disclosure:** AI assistance was used substantially to design, implement, document and test this prototype. The embedded classifier is a small local example-based model. Another model can optionally recommend a follow-up through a constrained review interface. The local-model transport was fixture-tested; a specific external provider or live account is not claimed.

**Team / affiliation:** Enter only the registered participant(s) displayed in the dashboard. Do not present the university, a motorsport team or a lab as an official partner.
