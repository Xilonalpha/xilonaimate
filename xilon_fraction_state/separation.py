"""Exact scoring of a single signed dyadic exponent-order case.

This module does not construct an exhaustive case partition or certify
that a case is feasible. A caller must do that separately.
"""
from typing import Optional


def safe_cut(coefficients: list[int]) -> int:
    """A gap strictly greater than this separates consecutive blocks."""
    mass = sum(abs(c) for c in coefficients)
    return (mass - 1).bit_length() if mass else 0


def score_case(coefficients: list[int], gaps: list[Optional[int]]) -> tuple[int, Optional[int]]:
    """Return sign and (for nonnegative coefficients) binary digit sum.

    Terms must be in nondecreasing exponent order. A gap of None denotes
    any integer gap strictly larger than safe_cut(coefficients). All other
    gaps must be explicit integers in [0, safe_cut(coefficients)].
    Signed inputs get an exact sign, but not a digit sum.
    """
    if not coefficients:
        if gaps:
            raise ValueError("gaps without terms")
        return 0, 0
    if len(gaps) != len(coefficients) - 1:
        raise ValueError("wrong number of gaps")
    cut = safe_cut(coefficients)
    subtotal, offset = coefficients[0], 0
    blocks = []
    for c, gap in zip(coefficients[1:], gaps):
        if gap is None:
            blocks.append(subtotal)
            subtotal, offset = c, 0
        else:
            if not isinstance(gap,int) or not 0 <= gap <= cut:
                raise ValueError("explicit gap outside case range")
            offset += gap
            subtotal += c << offset
    blocks.append(subtotal)
    highest = next((v for v in reversed(blocks) if v),0)
    sign = (highest > 0) - (highest < 0)
    weight = sum(v.bit_count() for v in blocks) if all(c>=0 for c in coefficients) else None
    return sign, weight


def representation(exponents: list[int], coefficients: list[int]):
    """Construct a case descriptor from a single concrete assignment."""
    if len(exponents) != len(coefficients):
        raise ValueError("size mismatch")
    items = sorted(zip(exponents,coefficients))
    coeff = [c for _,c in items]
    cut = safe_cut(coeff)
    gaps = [b[0]-a[0] for a,b in zip(items,items[1:])]
    return coeff, [d if d<=cut else None for d in gaps]
