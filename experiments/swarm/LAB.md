# Evidence replay fork

Local branch `lab/evidence-replay` starts at [9d3453458a4890801c0ac1e7968dc270d0a0cb16](https://github.com/Amarel-Taylor-Scott/idea-mutation-swarm-harness/tree/9d3453458a4890801c0ac1e7968dc270d0a0cb16). The experiment imports the original scoring modules in isolation. Upstream defaults and production behavior are unchanged.

Run in this directory with Python 3.10 or newer.

```sh
python3 -I evidence_replay.py --width 4 --depth 2
python3 -I evidence_replay.py --width 6 --depth 2
python3 -B -m unittest -v test_replay
```

**Experiment 1.** Rotate all six hazard categories through the starting position. For each rotation try the full control set, each single omission and an empty set. The test requires all 17 controls. In the default configuration the upstream simulator deliberately samples the first four categories. It reports every sampled path as passing for 34 of the 102 single omissions. Raising width to six catches all omissions on this fixture. That is the cheapest fix here. If the comparison also needs identical path counts for every candidate, the new fixed panel includes each two-category ordering and each individual category. At depth two that costs 36 paths per candidate. No combination interaction is modeled beyond the union of required controls. No runtime incident is simulated.

**Experiment 2.** The upstream deduplication function groups evidence using normalized source, metric, value and tokenized claim. The alternate identity function uses the exact case of paths and metrics, keeps word order, types, units and periods, and rejects missing inputs. It is an opt-in example for a narrow schema. Different representations of a single measurement can still split. Two independent sources with identical claims remain separate. The example does not test factual truth or source independence.

The 14 labeled pairs are regression fixtures chosen to expose edge cases. They were used to design the alternate rule, so its 14 passes are an in-sample result. For an independent test, add a new labeled packet before changing the policy again. Keep both baseline and variant outputs.
