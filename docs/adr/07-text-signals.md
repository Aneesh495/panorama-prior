# Text signals

## Decision

Tesseract 5.5.3 reads only re-encoded pixels. Discard low confidence words and count confidence-weighted character pairs, digits and non-ASCII characters. Store a bounded vector without the transcript.

## Consequences

Geocoding a recognized street name would assume a reliable transcription and expose raw text. Hashed features collide. English OCR has limited language coverage and the manual path defaults to zero text features.

[Implementation](../../panorama/ocr.py) · [Editable diagram](07-text-signals.dot)

![Text signals](07-text-signals.png)
