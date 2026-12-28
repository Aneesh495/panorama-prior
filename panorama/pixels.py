"""The only model input is a decoded RGB raster."""

from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_BYTES = 20_000_000
MAX_PIXELS = 30_000_000
SIZE = (800, 450)


class PixelError(ValueError):
    pass


def decode(raw: bytes) -> Image.Image:
    if not 0 < len(raw) <= MAX_BYTES:
        raise PixelError("image exceeds byte bounds")
    try:
        with Image.open(BytesIO(raw), formats=("JPEG", "PNG", "WEBP")) as im:
            if (
                im.width * im.height > MAX_PIXELS
                or min(im.size) < 32
                or getattr(im, "n_frames", 1) != 1
            ):
                raise PixelError("expected a still image within pixel limits")
            rgb = ImageOps.exif_transpose(im).convert("RGB")
            return Image.fromarray(np.asarray(rgb))
    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError,
        SyntaxError,
        OverflowError,
    ) as exc:
        raise PixelError("invalid or unsupported image") from exc


def read(path: Path) -> Image.Image:
    with path.open("rb") as fd:
        return decode(fd.read(MAX_BYTES + 1))


def encode(im: Image.Image) -> bytes:
    out = BytesIO()
    fresh = Image.fromarray(np.asarray(im.convert("RGB")))
    fresh.save(out, format="JPEG", quality=87, subsampling=1, optimize=True)
    return out.getvalue()


def street(im: Image.Image) -> Image.Image:
    return ImageOps.fit(im, SIZE, method=Image.Resampling.LANCZOS)
