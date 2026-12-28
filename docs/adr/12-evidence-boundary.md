# Evidence boundary

## Decision

Use a source inventory and a digest per evidence file. Validate the scope, independently recompute scalar outcomes, then re-run model inference. Rehash modified records before negative controls.

## Consequences

A checksum alone only detects accidental edits. A simulated external receipt cannot turn the offline run into a permitted session. Published release digests bind the exact bytes. The local verifier does not authenticate a publisher.

[Implementation](../../panorama/verify.py) · [Editable diagram](12-evidence-boundary.dot)

![Evidence boundary](12-evidence-boundary.png)
