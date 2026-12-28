# Panorama geometry

## Decision

Sample two perspective views of a 2:1 sphere at camera-relative yaw 0° and 135° with an 85° horizontal field of view. Interpolate across the seam and clamp rows at poles.

## Consequences

A flat crop distorts the horizon. A full sphere can include a footer and camera rig. The two views share a capture and must stay in one partition. A planar photo has only one view.

[Implementation](../../panorama/project.py) · [Editable diagram](03-panorama-geometry.dot)

![Panorama geometry](03-panorama-geometry.png)
