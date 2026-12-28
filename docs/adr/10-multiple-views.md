# Multiple views

## Decision

Average two posterior vectors from the same spherical capture. Preserve the larger novelty ratio. Evaluate the single-frame baseline on exactly the same paired subset.

## Consequences

Multiplying correlated views could give an artificially sharp posterior. Averaging can also erase useful evidence. In the frozen experiment it reduced country accuracy across all three seeds.

[Implementation](../../panorama/predict.py) · [Editable diagram](10-multiple-views.dot)

![Multiple views](10-multiple-views.png)
