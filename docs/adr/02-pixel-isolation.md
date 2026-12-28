# Pixel isolation

## Decision

Read RGB from an explicitly permitted image format. Honor orientation, drop the container, crop or project and write a new JPEG. The model receives arrays with no filenames or geotags.

## Consequences

Passing EXIF to a model would make it possible to infer the answer without visual reasoning. Visible text and scenery remain available. The audit checks dimensions, application segments and decoded metadata.

[Implementation](../../panorama/pixels.py) · [Editable diagram](02-pixel-isolation.dot)

![Pixel isolation](02-pixel-isolation.png)
