from __future__ import annotations

from math import acos, degrees, sqrt


def angle_between_points(
    a: tuple[float, float],
    b: tuple[float, float],
    c: tuple[float, float],
) -> float | None:
    ab = (a[0] - b[0], a[1] - b[1])
    cb = (c[0] - b[0], c[1] - b[1])
    ab_norm = sqrt(ab[0] * ab[0] + ab[1] * ab[1])
    cb_norm = sqrt(cb[0] * cb[0] + cb[1] * cb[1])
    if ab_norm == 0 or cb_norm == 0:
        return None

    cos_value = (ab[0] * cb[0] + ab[1] * cb[1]) / (ab_norm * cb_norm)
    cos_value = max(-1.0, min(1.0, cos_value))
    return degrees(acos(cos_value))
