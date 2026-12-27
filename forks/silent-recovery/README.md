# Recover when the scheduler receives no notification

Run `python3 -B probe.py` here. The fork keeps the earlier scheduler logic and changes the synthetic input stream to include read-only capacity checks. No service was contacted.

In each trial, account A runs out of capacity and account B has a ready job. Capacity silently returns at one of 12 possible minutes. There is one retry opportunity each minute until minute 12. The simulation checks status only while A is paused. A successful check permits a retry on the same tick. Probes cost one status lookup each, and a failed lookup does not authorize work.

| Minutes between probes | Resumed by minute 12 | Total probes | Longest observed delay on successes |
|---|---:|---:|---:|
| No probes | 0/12 | 0 | — |
| 1 | 12/12 | 78 | 0 |
| 2 | 12/12 | 42 | 1 |
| 3 | 12/12 | 30 | 2 |
| 4 | 12/12 | 24 | 3 |
| 5 | 10/12 | 19 | 4 |
| 6 | 12/12 | 18 | 5 |

The five-minute cadence misses returns at minute 11 or 12 because the final check was minute 10. A six-minute cadence gets a final check at minute 12. Change the horizon and phase before treating that ordering as meaningful. All 84 trials recorded one initial denial and delivered B’s job. The probe is assumed to report available capacity correctly. An extra control simulates no successful signal.
