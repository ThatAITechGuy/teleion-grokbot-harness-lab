# Baltor kit audit

Run `python3 -B kit_audit.py --verify` from this folder. The audit reads the two historical SQLite databases and the package shards in ~/projects/baltor/agent-kits. It checks database integrity, foreign keys, joins on kit ID, shard hashes, membership, manifests, byte counts and file hashes. It never runs archived kit code.

[Report](report.json) · [Review cards](cards.json)

The 2,039 kits differ in their source bindings. There are 1,946 source IDs, one byte-distinct runtime and eight distinct input fixtures. Within each operation all copies of the valid input, invalid input and expected output are byte-identical. Count test diversity by operation and fixture when budgeting additional evaluation.

A score of 0.46 leaves the 33 directly labeled examples. This threshold recovers the historical labels by construction. It is not independently validated for production. For a new trial, split by source ID, keep every input template in one partition and grade relevance independently.
