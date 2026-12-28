# Hierarchical loss

## Decision

Factor the probability of a leaf into continent, country and cell conditionals. Omit single-child branches. Optimize cross-entropy along the observed route with analytic gradients.

## Consequences

A flat classifier competes over all cells simultaneously. The hierarchy constrains mass but can overweight a wrong parent. The flat control shares the encoder, optimizer and input support.

[Implementation](../../panorama/partition.py) · [Editable diagram](08-hierarchical-loss.dot)

![Hierarchical loss](08-hierarchical-loss.png)
