# Geographic support

## Decision

Quantize longitude and sine of latitude onto equal-area cells. Index occupied cells by country. Use the training medoid of each occupied cell for point guesses, even where a border crosses the cell.

## Consequences

Using the geometric center can put a guess in water or outside the country. Medoids stay on observed support. A held-out city cannot be recovered as a trained leaf. The model has limited geographic reach.

[Implementation](../../panorama/partition.py) · [Editable diagram](05-geographic-support.dot)

![Geographic support](05-geographic-support.png)
