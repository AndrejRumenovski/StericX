"""Independent rational cap-integral fixtures; never reads StericX outputs.

Only exact dyadic input coordinates/radii are emitted. A rational alternating
series encloses pi; integrating circular cross-sections gives spherical caps.
Fixtures may be regenerated and compared, never silently changed by a test.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
from fractions import Fraction as F
from pathlib import Path


def atan_bounds(q, n=128):
    terms = [F((-1) ** k, (2 * k + 1) * q ** (2 * k + 1)) for k in range(n)]
    total = sum(terms, F(0))
    next_term = F((-1) ** n, (2 * n + 1) * q ** (2 * n + 1))
    return min(total, total + next_term), max(total, total + next_term)


def pi_bounds():
    a, b = atan_bounds(5)
    c, d = atan_bounds(239)
    return 16 * a - 4 * d, 16 * b - 4 * c


def volume_coefficient(radius):
    return F(4, 3) * radius**3


def intersection_coefficient(r, s, distance):
    if distance >= r + s:
        return F(0)
    if distance <= abs(r - s):
        return volume_coefficient(min(r, s))
    # The radical plane partitions the lens into two spherical caps.
    x = (distance**2 + r**2 - s**2) / (2 * distance)
    h, k = r - x, s - distance + x
    # Integral of pi*(r²-z²) from z=r-h to r, and the other cap.
    return h**2 * (r - h / 3) + k**2 * (s - k / 3)


def rounded(value, upper):
    out = float(value)
    if F(out) < value if upper else F(out) > value:
        out = math.nextafter(out, math.inf if upper else -math.inf)
    return out


def make_cases():
    pi_lo, pi_hi = pi_bounds()
    rng = random.Random(20261207)
    cases = []

    def emit(name, radius, atom_radius, distance, power=0, union=False, axis=0):
        scale = F(2) ** power
        r, s, d = [F(v) * scale for v in (radius, atom_radius, distance)]
        atom_center = [F(0)] * 3
        atom_center[axis] = d
        atom = dict(center=list(map(float, atom_center)), radius=float(s))
        lens = intersection_coefficient(r, s, d)
        if union:
            region = dict(center=[0.0] * 3, radius=float(d + r + s + scale))
            atoms = [dict(center=[0.0] * 3, radius=float(r)), atom]
            coefficient = volume_coefficient(r) + volume_coefficient(s) - lens
        else:
            region = dict(center=[0.0] * 3, radius=float(r))
            atoms = [atom]
            coefficient = lens
        # Binary64 JSON values must represent the intended rational inputs.
        assert F(atom["radius"]) == s and F(atom["center"][axis]) == d
        cases.append(
            dict(
                name=name,
                region=region,
                atoms=atoms,
                lower=rounded(coefficient * pi_lo, False),
                upper=rounded(coefficient * pi_hi, True),
            )
        )

    for power in [-600, -359, -300, -40, 0, 40, 300]:
        for label, r, s, d in [
            ("identical", 1, 1, 0),
            ("contained", 2, F(1, 2), F(1, 2)),
            ("internal_tangent", 2, 1, 1),
            ("disjoint", 1, 1, 3),
            ("tangent", 1, 1, 2),
            ("near_inside", 1, 1, 2 - F(1, 2**40)),
            ("near_outside", 1, 1, 2 + F(1, 2**40)),
            ("asymmetric_clipped", 2, F(3, 2), F(7, 4)),
        ]:
            for union in [False, True]:
                emit(
                    f"{label}_2^{power}_{'union' if union else 'clip'}",
                    r,
                    s,
                    d,
                    power,
                    union,
                    rng.randrange(3),
                )
    for index in range(144):
        r, s = F(rng.randrange(1, 65), 16), F(rng.randrange(1, 65), 16)
        d = F(rng.randrange(0, 129), 16)
        emit(f"seeded_{index}", r, s, d, 0, bool(index % 2), index % 3)
    assert len(cases) == 256
    return dict(
        seed=20261207,
        method="exact rational spherical-cap integrals; 128-term Machin pi enclosure",
        controller_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        pi_lower=str(pi_lo),
        pi_upper=str(pi_hi),
        cases=cases,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.output.open("x") as stream:
        json.dump(make_cases(), stream, indent=2, allow_nan=False)
        stream.write("\n")
