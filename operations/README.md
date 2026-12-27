# Operations experiments

Start with [26 review cards](cards.json). Each observation links back to one local record. The verification step, proposed change and metric describe experiments. No live job has been changed. [Evidence](evidence.json) contains the archive record IDs, source body hashes, aggregate counts and a comparison against the 181 Intel titles in the local index. This comparison establishes that no exact normalized title matched. It cannot rule out related ideas published elsewhere.

## A practical first test

In the saved automation logs, 4,218 of 4,271 failure reports described exhausted paid usage across 30 routine names. Another 49 described interruptions and four reported request limits. These count messages across exports, which can overlap. A completed scheduler event can still describe a skipped run.

[Replay](replay.py) tests three responses to those failure types. Its 15 synthetic events use two accounts, include a false recovery signal and a repeated receipt, and give a task a second opportunity after a missing receipt. Each row of [events.json](events.json) contains minute, account, job, outcome and an optional Boolean receipt. The event stream represents offered attempts and the outcome each would see if admitted. No account or remote service is contacted.

| Policy | Attempts | Payment denials | Distinct deliveries | Ready jobs missed | Duplicate deliveries |
|---|---:|---:|---:|---:|---:|
| Independent retries | 13 | 4 | 4 | 0 | 1 |
| Global pause | 7 | 1 | 3 | 1 | 0 |
| Account-specific pause | 8 | 1 | 4 | 0 | 0 |

Both pause variants wait for a capacity confirmation, hold a rate-limited job for three minutes and retry an interrupted job after one minute. Both suppress repeat deliveries by account and job. Those timings are fixture assumptions. Comparing the two pause variants isolates the scope decision. Comparing either with independent retries also changes delay and duplicate handling.

**Failure to watch** — if capacity returns silently, the account-specific pause can prevent valid work indefinitely. One test demonstrates this loss. A useful next variant would admit one low-cost probe after a maximum wait and measure both missed work and renewed denials. These synthetic results are not measured savings.

## Reproduce offline

Python 3 uses only the standard library. From this directory run

```sh
python3 -B -m unittest -v
python3 -B replay.py
```

[All 11 tests passed](tests.txt). [Saved traces](results.jsonl) contain one record per policy and a decision for each input. To fork the experiment, copy this directory and edit events.json in the copy. The tests expect the original fixture.

To regenerate the cards and audit their references, run `python3 -B build_cards.py`. This reads the original local archive in immutable read-only mode and rebuilds cards.json and evidence.json from [cases.psv](cases.psv). Each `archive:` identifier maps to the archive table's id field. Keep these internal observations private.
