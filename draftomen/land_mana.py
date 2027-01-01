"""Land mana sources shared by pick scoring and deck building."""

from __future__ import annotations

import re
from collections.abc import Iterable

from draftomen.carddb import COLOR_ORDER, CardInfo

_BASIC_LAND_TYPE_COLORS = (
    ("Plains", "W"),
    ("Island", "U"),
    ("Swamp", "B"),
    ("Mountain", "R"),
    ("Forest", "G"),
)
_QUOTED_TEXT_RE = re.compile(r'"[^"]*"|\u201c[^\u201d]*\u201d')
_ADD_CLAUSE_RE = re.compile(r":\s*Add ([^.\n]*)", re.IGNORECASE)
_FLEXIBLE_MANA_RE = re.compile(
    r"any color|chosen color|any type|any one color|any combination of colors",
    re.IGNORECASE,
)


def land_side(
    *,
    type_line: str | None,
    types: Iterable[str],
    subtypes: tuple[str, ...],
    oracle_text: str | None,
) -> tuple[str, str] | None:
    """Return a land face's type line and rules text.
    Use structured types when the corresponding text is missing.
    """
    line = type_line or " ".join(types)
    if not re.search(r"\bLand\b", line, re.IGNORECASE):
        return None
    if "—" not in line and subtypes:
        line += " — " + " ".join(subtypes)
    return line, oracle_text or ""


def land_mana_colors(*, card: CardInfo) -> tuple[str, ...]:
    """Return the colors produced by the land faces of a card."""
    sides = []
    for face in card.faces or (card,):
        side = land_side(
            type_line=face.type_line,
            types=face.types if isinstance(face, CardInfo) else (),
            subtypes=face.subtypes,
            oracle_text=face.oracle_text,
        )
        if side is not None:
            sides.append(side)
    return land_mana_colors_from_sides(
        land_sides=sides, produced_mana=card.produced_mana
    )


def land_mana_colors_from_sides(
    *, land_sides: list[tuple[str, str]], produced_mana: tuple[str, ...]
) -> tuple[str, ...]:
    """Return the colors a land makes from its own abilities, in WUBRG order.
    Fall back to produced_mana for flexible or unrecognized abilities.
    """
    ordered_produced = tuple(color for color in COLOR_ORDER if color in produced_mana)
    if not land_sides:
        return ordered_produced

    found: set[str] = set()
    for type_line, text in land_sides:
        side_colors = {
            color
            for land_type, color in _BASIC_LAND_TYPE_COLORS
            if re.search(rf"\b{land_type}\b", type_line)
        }
        clauses = _ADD_CLAUSE_RE.findall(_QUOTED_TEXT_RE.sub("", text))
        if not clauses and not side_colors:
            return ordered_produced
        for clause in clauses:
            if _FLEXIBLE_MANA_RE.search(clause):
                return ordered_produced
            side_colors.update(re.findall(r"\{([WUBRG])\}", clause))
        found |= side_colors
    return tuple(color for color in COLOR_ORDER if color in found)
