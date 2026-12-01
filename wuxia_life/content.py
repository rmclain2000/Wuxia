"""Perks, cultivation arts, and the quiet years between events."""

from dataclasses import dataclass, field

from wuxia_life.combat import CombatWeights


ROOTS = ("Fire", "Water", "Wood", "Metal", "Earth", "Mixed")

STAT_NAMES = ("qi", "health", "body", "sense", "alchemy")

STAT_LABELS = {
    "qi": "Qi",
    "health": "Health",
    "body": "Body",
    "sense": "Sense",
    "alchemy": "Alchemy",
}


@dataclass(frozen=True)
class Perk:
    id: str
    name: str
    summary: str
    qi: int = 0
    health: int = 0
    body: int = 0
    sense: int = 0
    alchemy: int = 0
    lifespan: int = 0
    # Applied only to body gained from the cultivation art.
    body_art_multiplier: int = 1
    weights: CombatWeights = field(default_factory=CombatWeights)


@dataclass(frozen=True)
class Art:
    id: str
    name: str
    summary: str
    element: str
    qi: int = 0
    health: int = 0
    body: int = 0
    sense: int = 0
    alchemy: int = 0
    weights: CombatWeights = field(default_factory=CombatWeights)


PERK_LIST = (
    Perk(
        id="bone_forging",
        name="Bone Forging Body",
        summary="Your bones drink impact. Body cultivation is more effective, and a body art's body gain is doubled.",
        health=1,
        body=2,
        body_art_multiplier=2,
        weights=CombatWeights(hp_body=0.2, phys_atk_body=0.3, phys_block_body=0.4),
    ),
    Perk(
        id="spirit_well",
        name="Open Spirit Well",
        summary="Qi gathers whether you call it or not.",
        qi=3,
        sense=1,
        weights=CombatWeights(spirit_atk_qi=0.25, spirit_block_qi=0.3, initiative_sense=0.1),
    ),
    Perk(
        id="cauldron_sense",
        name="Cauldron Sense",
        summary="You can smell a spoiled ingredient before it reaches the pot.",
        qi=1,
        alchemy=2,
        weights=CombatWeights(dodge_sense=0.15),
    ),
    Perk(
        id="long_pulse",
        name="Long Pulse",
        summary="Your lifespan sits deeper than your years.",
        health=1,
        lifespan=12,
        weights=CombatWeights(hp_health=0.25),
    ),
    Perk(
        id="clear_mind",
        name="Clear Mind",
        summary="Comprehension comes up through still water.",
        qi=1,
        sense=2,
        weights=CombatWeights(dodge_sense=0.3, initiative_sense=0.35),
    ),
    Perk(
        id="fate_thread",
        name="Red Fate Thread",
        summary="Small blessings find you in every kind of training.",
        qi=1,
        body=1,
        sense=1,
        alchemy=1,
        weights=CombatWeights(dodge_sense=0.1, initiative_sense=0.1),
    ),
)

ART_LIST = (
    Art(
        id="crimson_sun",
        name="Crimson Sun Scripture",
        summary="A harsh yang method. Qi surges, and the body runs hot.",
        element="Fire",
        qi=4,
        health=-1,
        sense=2,
        weights=CombatWeights(phys_atk_qi=0.15, spirit_atk_qi=0.4, spirit_block_qi=0.2),
    ),
    Art(
        id="earth_bone",
        name="Profound Earth Bone Art",
        summary="You cultivate by grinding bone against the weight of the earth.",
        element="Earth",
        qi=1,
        health=2,
        body=3,
        weights=CombatWeights(hp_body=0.15, phys_atk_body=0.35, phys_block_body=0.35),
    ),
    Art(
        id="verdant_cauldron",
        name="Verdant Cauldron Canon",
        summary="Alchemy and breath share one root.",
        element="Wood",
        qi=2,
        health=1,
        alchemy=3,
        weights=CombatWeights(hp_health=0.1, spirit_atk_qi=0.1),
    ),
    Art(
        id="white_tiger",
        name="White Tiger Tempering",
        summary="Metal qi is beaten into muscle and marrow.",
        element="Metal",
        qi=1,
        health=2,
        body=2,
        weights=CombatWeights(hp_body=0.1, phys_atk_body=0.3, phys_block_body=0.4),
    ),
    Art(
        id="nine_nether",
        name="Nine Nether Soul Method",
        summary="Yin qi pools quickly. It does not love the living body.",
        element="Water",
        qi=5,
        health=-1,
        sense=1,
        weights=CombatWeights(hp_health=-0.1, spirit_atk_qi=0.5, spirit_block_qi=0.25, phys_block_body=-0.15),
    ),
    Art(
        id="void_step",
        name="Void Step Manual",
        summary="Footwork and perception become the same art.",
        element="Mixed",
        qi=2,
        sense=3,
        weights=CombatWeights(dodge_sense=0.45, initiative_sense=0.4, phys_atk_body=-0.1),
    ),
)

QUIET_BEFORE = {
    0: "You hold a stance until the morning mist burns off the fields.",
    1: "You copy the village breathing count until your legs go numb.",
    2: "An elder taps your shoulder once and tells you to stand straighter.",
    3: "You carry water until the buckets stop shaking.",
    5: "Rain keeps the village indoors. You practice the breath where no one watches.",
    7: "You wake before the rooster and hold the stance in the dark.",
}

QUIET_AFTER = (
    "You sit with {art} until sweat salts your collar.",
    "The manual's first pages are already soft at the corners.",
    "{art} answers more readily than it did yesterday.",
)

PERKS = {perk.id: perk for perk in PERK_LIST}
ARTS = {art.id: art for art in ART_LIST}

ART_AGE = 8
BASE_LIFESPAN = 60
BASE_QI_PER_YEAR = 1
DRAFT_SIZE = 3
