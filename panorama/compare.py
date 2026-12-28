"""Reproducible replay permits rounding differences between BLAS implementations."""

from math import isclose


def equivalent(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, float):
        return isclose(left, right, rel_tol=1e-9, abs_tol=1e-9)
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(
            equivalent(left[key], right[key]) for key in left
        )
    if isinstance(left, list):
        return len(left) == len(right) and all(
            equivalent(a, b) for a, b in zip(left, right, strict=True)
        )
    return left == right
