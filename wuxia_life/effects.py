"""Turn the perk, art, and root into the numbers a year actually changes."""

from dataclasses import replace

from wuxia_life.content import (
    ARTS,
    BASE_QI_PER_YEAR,
    PERKS,
    STAT_LABELS,
    STAT_NAMES,
    TRAITS,
)
from wuxia_life.event_types import EventChoice
from wuxia_life.model import Character, Gains


def yearly_gains(character: Character) -> Gains:
    """Passive cultivation for one year. Requires a chosen perk."""
    perk = PERKS[character.perk_id]
    art = ARTS[character.art_id] if character.art_id else None

    art_body = art.body if art else 0
    if art_body:
        art_body *= perk.body_art_multiplier

    qi = BASE_QI_PER_YEAR + perk.qi + (art.qi if art else 0)
    if art and _root_matches(character.spiritual_root, art.element):
        qi += 1

    return Gains(
        qi=qi,
        health=perk.health + (art.health if art else 0),
        body=perk.body + art_body,
        sense=perk.sense + (art.sense if art else 0),
        alchemy=perk.alchemy + (art.alchemy if art else 0),
    )


def choice_gains(character: Character, choice: EventChoice) -> Gains:
    gains = Gains(**{name: getattr(choice, name) for name in STAT_NAMES}, affinity=choice.affinity)
    if choice.bonus == "art_best":
        gains = add_gains(gains, _art_best_bonus(character))
    for trait_id in character.traits:
        stat = TRAITS[trait_id].stat
        value = getattr(gains, stat)
        if value > 0:
            gains = replace(gains, **{stat: value + 1})
    return gains


def add_gains(*parts: Gains) -> Gains:
    totals = {name: 0 for name in STAT_NAMES}
    for part in parts:
        for name, value in part:
            totals[name] += value
    totals["affinity"] = sum(part.affinity for part in parts)
    return Gains(**totals)


def apply_gains(character: Character, gains: Gains) -> None:
    character.qi = max(0, character.qi + gains.qi)
    character.health = max(1, character.health + gains.health)
    character.body = max(0, character.body + gains.body)
    character.sense = max(0, character.sense + gains.sense)
    character.alchemy = max(0, character.alchemy + gains.alchemy)
    character.affinity = max(-100, min(100, character.affinity + gains.affinity))


def describe_gains(gains: Gains) -> str:
    parts = []
    for name, value in gains:
        if value:
            sign = "+" if value > 0 else ""
            parts.append(f"{STAT_LABELS[name]} {sign}{value}")
    if gains.affinity:
        sign = "+" if gains.affinity > 0 else ""
        parts.append(f"Affinity {sign}{gains.affinity}")
    return ", ".join(parts) if parts else "no change"


def synergy_notes(character: Character, art_id: str) -> list[str]:
    """Sentences that explain why an art's yearly line looks the way it does."""
    art = ARTS[art_id]
    perk = PERKS[character.perk_id] if character.perk_id else None
    notes = []
    if perk and perk.body_art_multiplier > 1 and art.body:
        notes.append(
            f"{perk.name} multiplies this art's body gain by {perk.body_art_multiplier}."
        )
    if _root_matches(character.spiritual_root, art.element):
        notes.append(f"Your {character.spiritual_root} root adds +1 Qi with this art.")
    return notes


def with_perk(character: Character, perk_id: str) -> Character:
    return replace(character, perk_id=perk_id, art_id=None)


def with_art(character: Character, art_id: str) -> Character:
    return replace(character, art_id=art_id)


def _root_matches(root: str, element: str) -> bool:
    return root == "Mixed" or root == element


def _art_best_bonus(character: Character) -> Gains:
    art = ARTS[character.art_id]
    ranked = [(getattr(art, name), -index, name) for index, name in enumerate(STAT_NAMES)]
    best = max(ranked)[2]
    return Gains(**{best: 2})
