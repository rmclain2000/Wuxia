"""Current faction, and the house or sect under it.

Civilian and Military stand alone. Merchant names a house. Sect names a sect.
"""

from dataclasses import dataclass

from wuxia_life.content import STAT_LABELS
from wuxia_life.model import Character


CIVILIAN = "civilian"
MERCHANT = "merchant"
MILITARY = "military"
SECT = "sect"

FACTION_NAMES = {
    CIVILIAN: "Civilian",
    MERCHANT: "Merchant",
    MILITARY: "Military",
    SECT: "Sect",
}

SUBFACTION_FACTIONS = (MERCHANT, SECT)


@dataclass(frozen=True)
class Invitation:
    faction_id: str
    pitch: str
    after: str
    stat: str | None = None
    minimum: int = 0

    def available(self, character: Character) -> bool:
        return self.stat is None or getattr(character, self.stat) >= self.minimum

    @property
    def requirement(self) -> str:
        return f"{STAT_LABELS[self.stat]} {self.minimum}+" if self.stat else "Open"


INVITATIONS = (
    Invitation(CIVILIAN, "Keep your own hours and answer to no master.",
               "Grandmother slips the spare house key onto your cord. It fits beside your birth charm."),
    Invitation(MERCHANT, "Learn the roads and the price of a promise.",
               "Your first entry in the house ledger is a debt: one pair of traveling shoes.", "sense", 12),
    Invitation(MILITARY, "Take a place on the wall.",
               "The quartermaster turns your cuffs up twice. 'You'll grow into them.'", "body", 12),
    Invitation(SECT, "Climb the mountain as an outer disciple.",
               "A senior ties your sash. The knot takes one hand and three tries to undo.", "qi", 28),
)


# Affinity at or beyond these values is extreme. Negative is evil.
EXTREME_AFFINITY = 60
# "low" means hostile to extreme evil. "high" means hostile to extreme good.
MILITARY_HOSTILE_TO = "low"


@dataclass(frozen=True)
class Subfaction:
    id: str
    name: str
    faction_id: str
    summary: str
    hostile_to: str | None = None


HOUSES = (
    Subfaction("gold_abacus", "Gold Abacus House", MERCHANT, "Coin, grain, and careful books.", "low"),
    Subfaction("silk_relay", "Silk Relay House", MERCHANT, "Caravans and news from downriver."),
    Subfaction("salt_cart", "Salt Cart Compact", MERCHANT, "Heavy goods and the roads that carry them.", "high"),
    Subfaction("herb_stall", "Hundred Herb Stall", MERCHANT, "Medicines, roots, and the people who buy them."),
)

SECTS = (
    Subfaction("azure_cloud", "Azure Cloud Sect", SECT, "Sword qi and the high peaks.", "low"),
    Subfaction("iron_bell", "Iron Bell Sect", SECT, "Body tempering and the temple drums.", "low"),
    Subfaction("quiet_pool", "Quiet Pool Sect", SECT, "A still mind and hidden arts.", "low"),
    Subfaction("crimson_furnace", "Crimson Furnace Sect", SECT, "Fire, furnaces, and pills.", "high"),
    Subfaction("white_marsh", "White Marsh Sect", SECT, "Tracking, beasts, and the outer wilds.", "low"),
)

SUBFACTIONS = {item.id: item for item in (*HOUSES, *SECTS)}


def subfactions_for(faction_id: str) -> tuple[Subfaction, ...]:
    if faction_id == MERCHANT:
        return HOUSES
    if faction_id == SECT:
        return SECTS
    return ()


def format_faction(character: Character) -> str:
    name = FACTION_NAMES[character.faction_id]
    if character.subfaction_id:
        return f"{name}, {SUBFACTIONS[character.subfaction_id].name}"
    return name


def assign_faction(character: Character, faction_id: str, subfaction_id: str | None = None) -> str | None:
    """Set the current faction. Return the new label when it actually changes."""
    before = format_faction(character)
    character.faction_id = faction_id
    if faction_id in SUBFACTION_FACTIONS:
        character.subfaction_id = subfaction_id
    else:
        character.subfaction_id = None
    after = format_faction(character)
    if before == after:
        return None
    return after


def affinity_label(value: int) -> str:
    if value >= EXTREME_AFFINITY:
        return "Righteous"
    if value >= 20:
        return "Kind"
    if value > -20:
        return "Neutral"
    if value > -EXTREME_AFFINITY:
        return "Cruel"
    return "Villainous"


def membership_hostility(character: Character) -> str | None:
    """The extreme this life's own faction will not abide."""
    if character.subfaction_id:
        return SUBFACTIONS[character.subfaction_id].hostile_to
    if character.faction_id == MILITARY:
        return MILITARY_HOSTILE_TO
    return None


def faces_hostility(character: Character, direction: str, scope: str) -> bool:
    """True when an extreme affinity has made a faction openly hostile."""
    if direction == "high" and character.affinity < EXTREME_AFFINITY:
        return False
    if direction == "low" and character.affinity > -EXTREME_AFFINITY:
        return False
    if direction not in {"high", "low"}:
        return False
    own = membership_hostility(character)
    if scope == "own":
        return own == direction
    # Outsiders who hate this extreme still come, even when your own people do too.
    if scope == "other":
        return True
    return False


def choice_prefix(faction_id: str | None, subfaction_id: str | None) -> str:
    if subfaction_id:
        return SUBFACTIONS[subfaction_id].name
    if faction_id:
        return FACTION_NAMES[faction_id]
    return ""
