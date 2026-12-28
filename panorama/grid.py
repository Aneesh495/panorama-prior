"""Equal-area cylindrical grid. Latitude bands are uniform in sin(latitude)."""

from math import asin, degrees, radians, sin

from .geo import Point


def cell(point: Point, level: int = 8) -> str:
    if type(level) is not int or not 0 <= level <= 16:
        raise ValueError("invalid grid resolution")
    rows = 2**level
    row = min(rows - 1, int((sin(radians(point.lat)) + 1) * rows / 2))
    column = int((point.lon + 180) * rows / 180) % (2 * rows)
    return f"{level}/{row}/{column}"


def bounds(key: str) -> tuple[float, float, float, float]:
    level, row, column = map(int, key.split("/"))
    if not 0 <= level <= 16:
        raise ValueError("invalid cell")
    rows = 2**level
    if not (0 <= row < rows and 0 <= column < 2 * rows):
        raise ValueError("invalid cell")
    south = degrees(asin(2 * row / rows - 1))
    north = degrees(asin(2 * (row + 1) / rows - 1))
    return south, column * 180 / rows - 180, north, (column + 1) * 180 / rows - 180
