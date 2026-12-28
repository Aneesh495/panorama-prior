# Scoring and replay

## Decision

Choose the medoid maximizing expected Atlas points. Independently score its great-circle error. Keep the highest probability country separate from the utility-optimal point. A browser replay stores the observed view identifiers and submitted coordinate.

## Consequences

A maximum mass leaf can lose to a medoid near several smaller leaves. The event verifier recomputes the result and rejects client-supplied scores. A local player can inspect the dataset, so this is a research benchmark without anti-cheat guarantees.

[Implementation](../../panorama/game.py) · [Editable diagram](11-scoring-and-replay.dot)

![Scoring and replay](11-scoring-and-replay.png)
