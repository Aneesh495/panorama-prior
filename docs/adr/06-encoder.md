# Encoder

## Decision

A shared learned transform maps 4 × 4 RGB tokens to 32 features. Spatial pooling retains coarse layout. A dense layer mixes learned features with vegetation, facade, skyline and line proxies.

## Consequences

A spatially uniform histogram discards road orientation. A larger pretrained network would add external training history. The small encoder is trainable on a laptop and can overfit a camera sequence.

[Implementation](../../panorama/model.py) · [Editable diagram](06-encoder.dot)

![Encoder](06-encoder.png)
