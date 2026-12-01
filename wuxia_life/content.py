"""Perks, cultivation arts, and the handwritten events of a young life."""

from dataclasses import dataclass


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


@dataclass(frozen=True)
class EventChoice:
    label: str
    qi: int = 0
    health: int = 0
    body: int = 0
    sense: int = 0
    alchemy: int = 0
    # "art_best" grants +2 to the art's strongest stat.
    bonus: str = ""


@dataclass(frozen=True)
class LifeEvent:
    age: int
    title: str
    text: str
    choices: tuple[EventChoice, ...]


PERK_LIST = (
    Perk(
        id="bone_forging",
        name="Bone Forging Body",
        summary="Your bones drink impact. Body cultivation is more effective, and a body art's body gain is doubled.",
        health=1,
        body=2,
        body_art_multiplier=2,
    ),
    Perk(
        id="spirit_well",
        name="Open Spirit Well",
        summary="Qi gathers whether you call it or not.",
        qi=3,
        sense=1,
    ),
    Perk(
        id="cauldron_sense",
        name="Cauldron Sense",
        summary="You can smell a spoiled ingredient before it reaches the pot.",
        qi=1,
        alchemy=2,
    ),
    Perk(
        id="long_pulse",
        name="Long Pulse",
        summary="Your lifespan sits deeper than your years.",
        health=1,
        lifespan=12,
    ),
    Perk(
        id="clear_mind",
        name="Clear Mind",
        summary="Comprehension comes up through still water.",
        qi=1,
        sense=2,
    ),
    Perk(
        id="fate_thread",
        name="Red Fate Thread",
        summary="Small blessings find you in every kind of training.",
        qi=1,
        body=1,
        sense=1,
        alchemy=1,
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
    ),
    Art(
        id="earth_bone",
        name="Profound Earth Bone Art",
        summary="You cultivate by grinding bone against the weight of the earth.",
        element="Earth",
        qi=1,
        health=2,
        body=3,
    ),
    Art(
        id="verdant_cauldron",
        name="Verdant Cauldron Canon",
        summary="Alchemy and breath share one root.",
        element="Wood",
        qi=2,
        health=1,
        alchemy=3,
    ),
    Art(
        id="white_tiger",
        name="White Tiger Tempering",
        summary="Metal qi is beaten into muscle and marrow.",
        element="Metal",
        qi=1,
        health=2,
        body=2,
    ),
    Art(
        id="nine_nether",
        name="Nine Nether Soul Method",
        summary="Yin qi pools quickly. It does not love the living body.",
        element="Water",
        qi=5,
        health=-1,
        sense=1,
    ),
    Art(
        id="void_step",
        name="Void Step Manual",
        summary="Footwork and perception become the same art.",
        element="Mixed",
        qi=2,
        sense=3,
    ),
)

EVENT_LIST = (
    LifeEvent(
        age=4,
        title="The Herbalist's Basket",
        text="A traveling herbalist lets you handle her basket of roots while she bargains.",
        choices=(
            EventChoice("Sort every root carefully.", alchemy=2),
            EventChoice("Taste a bitter leaf she did not name.", health=-1, sense=2),
        ),
    ),
    LifeEvent(
        age=6,
        title="The Iron Dummy",
        text="Older children dare you to strike the iron dummy behind the militia yard.",
        choices=(
            EventChoice("Hit it until your arms shake.", health=-1, body=2),
            EventChoice("Match your breath to the ringing.", qi=2, sense=1),
        ),
    ),
    LifeEvent(
        age=10,
        title="Opening Cycle",
        text="You attempt the opening cycle of {art}.",
        choices=(
            EventChoice("Force the qi through.", qi=3, health=-1),
            EventChoice("Follow only what the art makes easy.", bonus="art_best"),
        ),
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
EVENTS = {event.age: event for event in EVENT_LIST}

ART_AGE = 8
BASE_LIFESPAN = 60
BASE_QI_PER_YEAR = 1
DRAFT_SIZE = 3
