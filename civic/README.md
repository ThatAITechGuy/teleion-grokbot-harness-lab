# Historical permit and citation checks

Run 25 comparisons against two frozen databases with Python 3.10 or newer. No packages or network access are required. The [cards](cards.json) contain the question, baseline, changed rule and verification command. The [evidence](evidence.json) includes the SQL, counts, signed differences and database hashes.

## Run locally

```sh
cd ~/Grokbot-Lab-20261227/civic
python3 -B civic.py --verify
python3 -B civic.py --case elevator --verify
python3 -B -m unittest -v test_civic
```

To change an assumption, copy civic.py into a scratch directory and edit one predicate. For example, change the cutoff in recentjoin to 2015. Run the copy with `--case recentjoin --output trial-2015` and compare trial-2015/evidence.json with the original. A difference measures sensitivity to the changed rule. Keep the baseline intact. Use `--root` to point to another copy of the Continuation directory with its Municipal and Chicago subdirectories.

## Results from the December 25 recovery

| Review question | Baseline | Changed rule | Practical consequence |
|---|---:|---:|---|
| What happens to Chicago elevator records if status is required? | 12,365 | 0 with known status | Route missing data separately. |
| Does the page selected affect Chicago renovation volume? | 4,000 on part 13 | 1,857 on part 41 | The 20,000-row parts have different mixes. Neither represents a time period. |
| How many Chicago citations attach to a docket? | 4,466 citation keys | 4,159 docket keys | Use the key aligned to the review task. |
| How many New York permit rows link to warehouse-class lots? | 311 matches | 4 dated 2020 or later | Review age before relying on linked records. |
| How broad is a San Francisco new construction search? | 264 dated exact matches | 1,402 including wood-frame | Confirm category coverage before forecasting. |

The [verification run](verification.txt) reproduced all 25 pairs. [Seven tests](tests.txt) passed, including a synthetic fixture for duplicate job IDs, missing status and punctuation differences, agreement with the sealed source digest list, a regrade against extracted CSVs and a check that the databases open read-only. The CSVs are additional views of the same material, so agreement checks consistency within the archive.

## Limits

The municipal archive is a set of paginated extracts. Each city studied here supplied 200,000 permit rows. The New York lot extract contains 205,000 lot identifiers and overrepresents Brooklyn. The separate Chicago citation query reached its 5,000-row cap, retained 4,993 relevant rows and ends in February 2024 by issue date. No current property or business status can be inferred. The counts are useful for testing a classifier, reporting rule or filter. These cohorts overlap and cannot be summed. No record-level addresses, names or case identifiers appear in the results.
