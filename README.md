# Panorama Prior

A street-level geolocation research bench. The first slice scores a guess against a reference coordinate.

```sh
python3 -m panorama score 48.85 2.35 51.50 -0.12
python3 -m unittest discover -s tests
```

The original Atlas rules use a spherical Earth of radius 6371.0088 km and award the nearest integer to 5000 × exp(−distance in km / 1200). The benchmark reports distance directly.
