<!-- TELEION_CAPSTONE_HERO -->
![Teleion Verification Harness & Multi-Modal Swarm Metrology Lab](assets/capstone_hero.jpg)

> **157 Sanitized Experiment Cards, 6 Python Verification Harnesses & Unified `(μ + λ)` + NSGA-II + MAP-Elites Swarm Forge (`124` evolved elites, `96.8 PASS_ULTRAREAL` capstone visual).**

---
<!-- /TELEION_CAPSTONE_HERO -->

# Grok Bot experiment library

[Open the offline workbench](Open.html) · [Review table](review.csv) · [Machine-readable cards](cards.json) · [Private bits](cards.jsonl)

December 27, 2026 · This is a local research collection. It combines recovered Grok Bot records with relevant Baltor archives, companion studio work, an agent operations blueprint and public repository evidence. The source on each card distinguishes the provenance. No new cards were posted from this lab. No production scheduler or live account setting was changed.

## Start here

1. **Swarm** opens on the missing-control test. Move the width slider from four to six. The results come from saved Python runs. Open [the fork](experiments/swarm/LAB.md) to change the experiment.
2. **Operations** includes a [silent recovery fork](forks/silent-recovery/README.md). Vary the deadline before choosing how often a paused scheduler should check capacity.
3. **Kits** shows how a score threshold changes the number of retained kits. The 2,039 archived packages have eight distinct input fixtures. The next useful work is to test new inputs on each operation.
4. **Civic data** opens 25 pairs of historical aggregate queries. Each card includes the SQL. A limitation in status coverage changes the elevator sample from 12,365 records to zero.
5. **Creative** includes tests for compositing, captions, camera motion, layout and parameter coverage. **Guardrails** lets you inspect expected and observed behavior side by side.

Each of the 157 cards has a source, verification method, proposed change and metric. The evidence labels apply to the baseline finding. They do not certify every proposed follow-up.

| Collection | Cards | Evidence |
|---|---:|---|
| [Swarm](experiments/swarm/LAB.md) | 11 | Local comparison of two rules against synthetic controls |
| [Agent kits](components/README.md) | 12 | Recomputed package and score counts |
| [Operations](operations/README.md) and [probe variant](forks/silent-recovery/README.md) | 27 | Two synthetic comparisons and 25 further tests proposed from the archive |
| [Civic data](civic/README.md) | 25 | Paired queries on two historical databases |
| [Creative](creative/README.md) | 28 | 15 synthetic checks and 13 further proposals |
| [Guardrails](guardrails/README.md) | 40 | 40 synthetic pairs, nine with additional simulation limits |
| [Upstream](evidence/cards.json) | 14 | Test proposals developed from six public files in four repositories |

**37 measured findings, 68 synthetic cards and 52 proposals.** Several cards share an experiment. Repeated cards do not increase the experimental sample size. No exact normalized title overlapped the 181 earlier submissions. Similar ideas may still exist.

## Edit a card or fork a harness

Select a decision on a card or use **Fork & edit** to make a local draft. Follow the original source, change one variable and define success before rerunning the test. **Export work** saves forks and review decisions as JSON. **Import** restores that file. Browser storage for local files can vary. Export before closing. Editing a card never automatically runs code.

To copy a runnable experiment, use Python 3.11 or newer on this Mac. For example, create an operations fork and change its events.json in the new folder. Use a fresh name for each trial. Existing directories are protected against replacement.

```sh
cd ~/Grokbot-Lab-20261227
python3 -B fork.py operations delayed-signal
cd forks/delayed-signal
python3 -B replay.py
```

Supported groups are operations, creative, guardrails, civic, components and swarm. The optional `--review FILE` carries an exported review with the code. Each copy has a starting hash list. The [swarm changes](experiments/evidence-replay.patch) are also staged on the local branch lab/evidence-replay based on [9d34534](https://github.com/Amarel-Taylor-Scott/idea-mutation-swarm-harness/tree/9d3453458a4890801c0ac1e7968dc270d0a0cb16). No remote changes were made.

## What the fork found

* The original sampler uses four of six starting hazards. With 17 individual controls removed one at a time and six starting orders, it missed 34 of 102 omissions. Using all six caught all of them. The fixed two-step panel costs 3,672 path checks across the 102 cases compared with 476 for the original sampler. Use width six and depth one first if the sole question is whether a required control is absent.
* The original fingerprint rule agreed with six of 14 purpose-built pairs. The alternative agreed with all 14, retaining units, time period, word order, path case, value types and missing-field handling. This is an in-sample regression test. Establish a new test set before promoting the change.
* Holding jobs only for the affected payer preserved four deliveries in the original synthetic replay. Holding all accounts missed one ready job. Without any recovery signal, the affected account can stay paused. In the second experiment a three-minute probe recovered all 12 jobs with 30 checks. One-minute polling took 78. These are fixture results, not observed cost savings.

## Search and release evidence

[312 distinct Intel results](evidence/leads.json) came from 12 topic searches. These are leads for review. Primary sources still need checking. Source snapshots include [claim consistency](https://github.com/Amarel-Taylor-Scott/claim-consistency-auditor), [evaluation evidence](https://github.com/Amarel-Taylor-Scott/evaluation-evidence-kit), [operational patterns](https://github.com/Amarel-Taylor-Scott/common-capability-actions) and [review policies](https://github.com/Amarel-Taylor-Scott/open-harness-hub). Related references include [SQLite integrity checks](https://sqlite.org/pragma.html#pragma_integrity_check), [stateful test design](https://hypothesis.readthedocs.io/en/latest/stateful.html) and [Python JSON parsing](https://docs.python.org/3/library/json.html).

The [earlier sender snapshot](evidence/queue.json) reported 41 shown, 140 waiting and zero refused out of 181 submissions. [Nine item pages](evidence/public-pages.json) were individually matched by title and source. The latest 100 rows cannot confirm the identity of every published record.

A [later snapshot](evidence/latest.json) for the same sender showed 246 total, 41 shown, 205 waiting and zero refused. The extra 65 waiting rows match all 65 distinct source URLs in the separate teleion-generation project. **Generation** lists those [drafts and links](evidence/generation.json) separately. The [link check](evidence/graph-checks.json) tested removing each of the 65 entries in turn. FastNoiseLite has four incoming links, the most in this snapshot. A relationship in the catalog does not prove format compatibility. No repository in this collection was installed automatically.

## Reproduce and verify

From this folder, `python3 -B verify.py` reruns the six main harnesses and the 15 width/depth settings. [Verification log](verification.json) records all eight command results, including 36 regression tests. The separate `python3 -B test_ui.py` uses the installed Chromium headless shell to test the workbench. [Source fingerprints](evidence/source-checks.json) are SHA-256 hashes of files or individual archive bodies. The original evidence, including the December 25 municipal snapshots, the Baltor package store and the agent blueprint, remains in its original location. Keep those paths for a full local rerun. The standalone browser page carries saved results and does not require these databases to open.

Keep this folder private. Archived material, local source paths, job reports and side-by-side comparisons are research evidence. The examples do not validate production behavior. No new open-weight model was selected or run.
