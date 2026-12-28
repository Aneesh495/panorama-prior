"""Equirectangular sampling in camera-relative degrees."""

from math import isfinite, radians, tan

import numpy as np
from PIL import Image

from .pixels import SIZE, PixelError


def view(im: Image.Image, yaw: float, pitch: float = 0, hfov: float = 85) -> Image.Image:
    if im.width != 2 * im.height:
        raise PixelError("a 2:1 panorama is required")
    if not isfinite(yaw) or not -40 <= pitch <= 40 or not 25 <= hfov <= 100:
        raise PixelError("invalid camera angles")
    w, h = SIZE
    scale = 2 * tan(radians(hfov) / 2) / w
    y, x = np.indices((h, w), dtype=np.float64)
    x = (x + 0.5 - w / 2) * scale
    y = (h / 2 - y - 0.5) * scale
    p = radians(pitch)
    forward = np.cos(p) - y * np.sin(p)
    up = np.sin(p) + y * np.cos(p)
    longitude = np.arctan2(x, forward) / (2 * np.pi) + 0.5 + (yaw % 360) / 360
    latitude = np.arctan2(up, np.hypot(x, forward)) / np.pi
    u = (longitude * im.width - 0.5) % im.width
    v = np.clip((0.5 - latitude) * im.height - 0.5, 0, im.height - 1)
    x0, y0 = u.astype(int), v.astype(int)
    x1, y1 = (x0 + 1) % im.width, np.minimum(y0 + 1, im.height - 1)
    a, b = (u - x0)[..., None], (v - y0)[..., None]
    rgb = np.asarray(im)
    top = rgb[y0, x0] * (1 - a) + rgb[y0, x1] * a
    bottom = rgb[y1, x0] * (1 - a) + rgb[y1, x1] * a
    return Image.fromarray(np.rint(top * (1 - b) + bottom * b).astype("uint8"))
