# Partition integrity

## Decision

Hold cities and equal-area cells out as groups. Reject shared dates, contributors, sequences, originals and frames. Check every cross-partition pair for distance under 25 km or dHash distance at most five.

## Consequences

Random frame splits allow consecutive video frames to appear on both sides. Removing conflicts reduces the corpus. City holdouts still allow shared weather, provider hardware and country-specific styles.

[Implementation](../../panorama/audit.py) · [Editable diagram](04-partition-integrity.dot)

![Partition integrity](04-partition-integrity.png)
