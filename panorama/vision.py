"""Features depend only on oriented pixels. The named cues are proxies."""

import numpy as np
from PIL import Image

from .raster import SIZE


def raster(image):
    return np.asarray(image.resize(SIZE, Image.Resampling.BILINEAR), dtype=np.float64) / 255


def patches(rgb):
    # 8 x 12 learned tokens, each with a 4 x 4 RGB layout.
    small = rgb.reshape(32, 2, 48, 2, 3).mean((1, 3))
    return small.reshape(8, 4, 12, 4, 3).transpose(0, 2, 1, 3, 4).reshape(96, 48)


def zones(signal):
    return signal.reshape(4, 16, 4, 24).mean((1, 3)).ravel()


def direction_features(rgb):
    # Use twice the central difference of summed integer channels. A
    # diagonal edge must land in the same bin on every CPU, including
    # when atan2 would differ by one ulp at an octant boundary.
    light = np.rint(rgb * 255).astype(np.int32).sum(axis=2)
    h, v = np.gradient(light)
    h = (2 * h).astype(np.int32)
    v = (2 * v).astype(np.int32)
    x, y = np.abs(v), np.abs(h)
    # Octants are half-open, starting at -pi. At the negative axis
    # a zero vertical component has the same orientation as +pi.
    indices = np.select(
        [
            (h < 0) & (v < 0) & (x > y),
            (h < 0) & (v < 0),
            (h < 0) & (v >= 0) & (x < y),
            (h < 0) & (v >= 0),
            (h >= 0) & (v >= 0) & (x > y),
            (h >= 0) & (v >= 0),
            (h >= 0) & (v < 0) & (x < y),
        ],
        [0, 1, 2, 3, 4, 5, 6],
        default=7,
    )
    weights = np.sqrt((h * h + v * v).astype(np.float64))
    counts = np.bincount(indices.ravel(), weights.ravel(), minlength=8)
    return counts / (weights.sum() + 1e-8)


def cues(rgb):
    r, g, b = rgb.transpose(2, 0, 1)
    light = rgb.mean(axis=2)
    h, v = np.gradient(light)
    green = np.maximum(0, g - 0.5 * (r + b))
    sky = (b > 0.52) & (b > r) & (g > 0.45) & (np.abs(v) + np.abs(h) < 0.06)
    horizon = np.abs(np.diff(sky.mean(axis=1)))
    skyline = (horizon * np.linspace(0, 1, len(horizon))).sum() / (horizon.sum() + 0.01)
    # Vertical/horizontal contrast captures facades. The signed diagonal
    # response describes road perspective and apparent camera roll.
    facade = np.maximum(0, np.abs(v) - np.abs(h))
    road = (light > 0.61) & (np.ptp(rgb, axis=2) < 0.2)
    yellow = (r > 0.45) & (g > 0.33) & (b + 0.13 < g)
    lines = (road | yellow) * (np.abs(h) + np.abs(v))
    lines[:32] = 0
    direction = direction_features(rgb)
    return np.concatenate(
        [
            zones(green),
            zones(sky),
            zones(facade),
            zones(lines),
            zones(h * v),
            zones(light),
            direction,
            [skyline, sky.mean(), yellow[32:].mean(), road[32:].mean()],
        ]
    )


def describe(image):
    rgb = raster(image)
    return patches(rgb), cues(rgb)
