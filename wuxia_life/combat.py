"""Combat ratings derived from Qi, Health, Body, and Sense.

The base ratios are the mortal default. A perk or cultivation art adds to
those ratios, so the same Body is worth more physical attack on a body path
than on a pure qi path. Higher initiative acts first. A fight spends a
separate pool of current HP that starts at max HP.
"""

from dataclasses import dataclass

from wuxia_life.model import Character


WEIGHT_FIELDS = (
    ("hp_health", "HP from Health"),
    ("hp_body", "HP from Body"),
    ("phys_atk_qi", "Phys Atk from Qi"),
    ("phys_atk_body", "Phys Atk from Body"),
    ("spirit_atk_qi", "Spirit Atk from Qi"),
    ("spirit_atk_body", "Spirit Atk from Body"),
    ("dodge_sense", "Dodge from Sense"),
    ("phys_block_body", "Phys Block from Body"),
    ("spirit_block_qi", "Spirit Block from Qi"),
    ("initiative_sense", "Initiative from Sense"),
)


@dataclass(frozen=True)
class CombatWeights:
    """Added to the base ratios. Zero means this source does not change that ratio."""

    hp_health: float = 0.0
    hp_body: float = 0.0
    phys_atk_qi: float = 0.0
    phys_atk_body: float = 0.0
    spirit_atk_qi: float = 0.0
    spirit_atk_body: float = 0.0
    dodge_sense: float = 0.0
    phys_block_body: float = 0.0
    spirit_block_qi: float = 0.0
    initiative_sense: float = 0.0


BASE_WEIGHTS = CombatWeights(
    hp_health=1.0,
    hp_body=0.2,
    phys_atk_qi=0.3,
    phys_atk_body=1.0,
    spirit_atk_qi=1.0,
    spirit_atk_body=0.3,
    dodge_sense=1.0,
    phys_block_body=1.0,
    spirit_block_qi=1.0,
    initiative_sense=1.0,
)


@dataclass(frozen=True)
class CombatProfile:
    max_hp: float
    physical_attack: float
    spiritual_attack: float
    dodge: float
    physical_block: float
    spiritual_block: float
    initiative: float


def add_weights(*parts: CombatWeights) -> CombatWeights:
    """Sum ratios. A penalty can shrink a ratio, and it cannot fall below zero."""
    totals = {}
    for name, _label in WEIGHT_FIELDS:
        total = sum(getattr(part, name) for part in parts)
        totals[name] = max(0.0, total)
    return CombatWeights(**totals)


def combined_weights(character: Character) -> CombatWeights:
    from wuxia_life.content import ARTS, PERKS

    parts = [BASE_WEIGHTS]
    if character.perk_id:
        parts.append(PERKS[character.perk_id].weights)
    if character.art_id:
        parts.append(ARTS[character.art_id].weights)
    return add_weights(*parts)


def combat_profile(character: Character) -> CombatProfile:
    weights = combined_weights(character)
    max_hp = character.health * weights.hp_health + character.body * weights.hp_body
    return CombatProfile(
        max_hp=max(1.0, max_hp),
        physical_attack=_rating(
            character.qi * weights.phys_atk_qi + character.body * weights.phys_atk_body
        ),
        spiritual_attack=_rating(
            character.qi * weights.spirit_atk_qi + character.body * weights.spirit_atk_body
        ),
        dodge=_rating(character.sense * weights.dodge_sense),
        physical_block=_rating(character.body * weights.phys_block_body),
        spiritual_block=_rating(character.qi * weights.spirit_block_qi),
        initiative=_rating(character.sense * weights.initiative_sense),
    )


def acts_before(first: CombatProfile, second: CombatProfile) -> bool:
    """Higher initiative takes the earlier turn."""
    return first.initiative > second.initiative


def describe_weights(weights: CombatWeights) -> str:
    parts = []
    for name, label in WEIGHT_FIELDS:
        value = getattr(weights, name)
        if value:
            sign = "+" if value > 0 else ""
            parts.append(f"{label} {sign}{value:.2f}")
    return ", ".join(parts) if parts else "no change to combat weights"


def format_profile(profile: CombatProfile) -> tuple[str, str]:
    return (
        (
            f"HP {profile.max_hp:.1f}   "
            f"Phys Atk {profile.physical_attack:.1f}   "
            f"Spirit Atk {profile.spiritual_attack:.1f}"
        ),
        (
            f"Dodge {profile.dodge:.1f}   "
            f"Phys Block {profile.physical_block:.1f}   "
            f"Spirit Block {profile.spiritual_block:.1f}   "
            f"Initiative {profile.initiative:.1f}"
        ),
    )


def _rating(value: float) -> float:
    return max(0.0, value)
