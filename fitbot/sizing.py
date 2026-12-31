"""Size maths for Fitbot. The rules come from docs/sizing-notes.md (fit team, October 2026).

Everything here is plain arithmetic and table look-ups. No model is involved.
Internally every size is a UK size. It is converted to the product's own system at the end.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass

CM_PER_INCH = 2.54

# The rows of the rule book's tables. Position is what links them: UK "DD" = US "DD" = EU "E".
UK_CUPS = ["AA", "A", "B", "C", "D", "DD", "E", "F", "FF", "G", "GG", "H"]
US_CUPS = ["AA", "A", "B", "C", "D", "DD", "DDD", "G", "H", "I", "J", "K"]
EU_CUPS = ["AA", "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K"]
CUPS = {"UK": UK_CUPS, "US": US_CUPS, "EU": EU_CUPS, "FR": EU_CUPS}

UK_BANDS = [28, 30, 32, 34, 36, 38, 40]
BANDS = {
    "UK": UK_BANDS,
    "US": UK_BANDS,
    "EU": [60, 65, 70, 75, 80, 85, 90],
    "FR": [75, 80, 85, 90, 95, 100, 105],
}

_SIZE_RE = re.compile(r"^\s*(\d{2,3})\s*([A-Za-z]{1,3})\s*$")


class NoSuchSize(ValueError):
    """The size is not in the rule book's tables."""


def cm_to_in(cm: float) -> float:
    return cm / CM_PER_INCH


def _round_half_up(value: float) -> int:
    # Python's round() sends halves to the even number (2.5 -> 2). The rule book rounds halves up.
    # The inner round() removes float noise such as 36.6 - 34.1 = 2.4999999999999996.
    return math.floor(round(value, 6) + 0.5)


def band_for_underbust(underbust_in: float) -> int:
    """Underbust in inches -> nearest even band. Exactly on an odd number goes up."""
    return _round_half_up(underbust_in / 2) * 2


def is_between_bands(underbust_in: float) -> bool:
    """Within half an inch of an odd number, so either neighbouring band can work."""
    nearest_odd = 2 * math.floor(underbust_in / 2) + 1
    return round(abs(underbust_in - nearest_odd), 6) <= 0.5


def cup_for_difference(diff_in: float) -> str:
    """Bust minus underbust, in inches -> UK cup letter."""
    index = _round_half_up(diff_in)
    if not 0 <= index < len(UK_CUPS):
        raise NoSuchSize(f"No cup for a difference of {diff_in:.1f} in")
    return UK_CUPS[index]


def recommend_uk(underbust_in: float, bust_in: float) -> str:
    """The UK size on her nearest band."""
    return f"{band_for_underbust(underbust_in)}{cup_for_difference(bust_in - underbust_in)}"


def parse_size(size: str) -> tuple[int, str]:
    """'34C' -> (34, 'C')."""
    match = _SIZE_RE.match(size or "")
    if not match:
        raise NoSuchSize(f"Not a bra size: {size!r}")
    return int(match.group(1)), match.group(2).upper()


def _translate(size: str, source: str, target: str) -> str:
    band, cup = parse_size(size)
    for system in (source, target):
        if system not in BANDS:
            raise ValueError(f"Unknown size system: {system!r}")
    if band not in BANDS[source] or cup not in CUPS[source]:
        raise NoSuchSize(f"{size} is not a {source} size")
    return f"{BANDS[target][BANDS[source].index(band)]}{CUPS[target][CUPS[source].index(cup)]}"


def to_system(uk_size: str, system: str) -> str:
    """UK size -> the size system a product is sold in."""
    return _translate(uk_size, "UK", system)


def to_uk(size: str, system: str) -> str:
    """A size in any system -> UK."""
    return _translate(size, system, "UK")


def sister_sizes(uk_size: str) -> dict:
    """The two sizes with the same cup volume on the neighbouring bands.

    Up a band means down a cup, and the other way round: 34C <-> 32D and 36B.
    """
    band, cup = parse_size(uk_size)
    index = UK_CUPS.index(cup)
    down = f"{band - 2}{UK_CUPS[index + 1]}" if index + 1 < len(UK_CUPS) else None
    up = f"{band + 2}{UK_CUPS[index - 1]}" if index - 1 >= 0 else None
    return {"band_down": down, "band_up": up}


@dataclass(frozen=True)
class Fit:
    """What the tape measure says, before we look at any product."""

    nearest: str
    between: bool
    smaller_band: str | None = None  # set only when between bands
    larger_band: str | None = None


def fit_for(underbust_in: float, bust_in: float) -> Fit:
    nearest = recommend_uk(underbust_in, bust_in)
    if not is_between_bands(underbust_in):
        return Fit(nearest, False)
    sisters = sister_sizes(nearest)
    if parse_size(nearest)[0] > underbust_in:
        return Fit(nearest, True, smaller_band=sisters["band_down"], larger_band=nearest)
    return Fit(nearest, True, smaller_band=nearest, larger_band=sisters["band_up"])
