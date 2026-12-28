# Calibration and novelty

## Decision

Fit a scalar temperature on calibration city country likelihood. Estimate novelty from the nearest training hidden vector and the calibration 90th percentile. Flag guesses below 40% country confidence or above the novelty threshold.

## Consequences

Calibration is based on just 37 captures. A high confidence label is not a detection guarantee. Measure both coverage and retained accuracy, including empty retained subsets.

[Implementation](../../panorama/calibration.py) · [Editable diagram](09-calibration-and-novelty.dot)

![Calibration and novelty](09-calibration-and-novelty.png)
