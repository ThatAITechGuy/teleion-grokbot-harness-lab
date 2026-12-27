# Offline guardrail lab

This harness reads the [40 case descriptions](../../projects/agent-operations-blueprint-2026-11-14/corner-cases.json) as data. It implements a small synthetic decision model for each case, runs the original and modified fixtures, and compares both outcomes with fixed expectations. No upstream code runs. No real accounts, databases, tools, models or network access are involved.

## Reproduce

Run from the guardrails directory with Python 3.10 or newer. Only the standard library is used.

```sh
cd ~/Grokbot-Lab-20261227/guardrails
python3 -B guardrails.py --verify
python3 -B guardrails.py --case L08 --verify
python3 -B -m unittest -v test_guardrails
```

[Cards](cards.json) identify the source and mutation. [Evidence](evidence.json) contains the source fingerprint and each pair’s inputs, expectations, observed outputs, scope limitations and original acceptance test. The case flag prints one pair while verification still checks all 40. The optional --write flag replaces local outputs, so retain a baseline copy before changing a rule.

## Read the results

All 40 pairs passed. Eight additional [regression tests](tests.txt) passed, including parent-first arrival order, positive authorization, expiration, quoted actions, delivery isolation, retry limits and queue accounting. In eight-case groups the IDs cover data meaning, access, routing, execution and release checks. Some mutations intentionally preserve the same decision. For example, changing the request text cannot give an unauthorized user a new capability.

The first L08 run exposed a mistake in the expected rejection count. Two bursts of ten and five batch jobs permit four completions and three waiting jobs, leaving eight rejections. A separate test now checks conservation across 24 burst sizes. The two fixture inputs have one interactive arrival per tick and zero wait under the simulated reservation rule.

All results apply to the synthetic models only. D04, A04, A05, A08, R02, E01, E03, L06 and L08 have further limits recorded in the evidence. No real-world acceptance test has been certified. For a stronger review, preserve the existing expectations, change the rule or test inputs independently and verify that the relevant check fails. A changed source file or saved result also causes verification to fail.
