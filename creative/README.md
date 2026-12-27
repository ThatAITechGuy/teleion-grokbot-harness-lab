# Creative tests for the Grok Bot lab

The 28 cards in [cards.json](cards.json) cover compositing, animation, caption timing, spatial layout and experiment design. The last five derive from recovered Grok Bot Layer Graph QA reports. The other 23 draw on related studio work in Documents, the December 3 frozen backup and local projects. These are companion methods. Authorship by Grok Bot is unconfirmed for the companion work.

Each card separates a source-backed observation, a verification step, a proposed change and a measure. The proposed changes are experiments. [sources.json](sources.json) records the names and hashes of 21 source records. An archive reference resolves by id in the archive table of the earlier recovery's private/index.sqlite. Paths and references stay local.

## Run the synthetic tests

From this folder, use Python 3 and its standard library.

```sh
python3 harness.py
python3 -m unittest -v test_harness.py
```

[Results](results.json) link each probe to its one-based position in cards.json. Fifteen controls passed and the harness detected all 15 deliberate changes. Six unit tests passed, including a relaxed threshold that intentionally missed one perturbation. The other 13 cards outline follow-up experiments. No source media, renderers, external libraries or services are used by the harness.

| Probe | Control | Perturbed |
| --- | ---: | ---: |
| Mean error after recompositing | 0 | 23.75 |
| Misconnected mesh edges | 0 | 3 |
| Subtitle overlap in milliseconds | 0 | 10 |
| Covered pairs across three design factors | 12 | 12 |
| Covered triples | 8 | 7 |
| Maximum change outside a mask | 0 | 1 |

The pair count stays perfect after removing one three-way combination. That missing combination is a useful candidate for the next real render. A different test holds mean brightness change constant and exposes a concentrated change using affected area.

## Fork the experiment

Copy settings.json to trial.json and change subtitle_overlap_allowed_ms from 0 to 10. Run the command below. Exit status 1 records a missed perturbation or a rejected control. Status 0 means every control passed and every chosen perturbation crossed its threshold.

```sh
python3 harness.py --settings trial.json --output trial-results.json
```

The examples use small generated arrays and numeric traces. Several simplify real measurements, including a one-dimensional landmark track in place of full camera projection. These thresholds are fixtures. Calibrate them with reviewed examples before using them on production material. The results do not establish audience preferences or validate the source films. Rebuild the source index with python3 build.py only on the original Mac with the full archive.
