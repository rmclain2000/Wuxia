"""Age-banded events from childhood through a long adult life.

Each year draws one event from the matching band. A choice can require a perk,
a faction, or an affinity. An event pinned to one age, such as the opening
cycle, always happens on that birthday.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from wuxia_life.content import PERKS
from wuxia_life.factions import CIVILIAN, choice_prefix, faces_hostility
from wuxia_life.model import Character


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
    perk_id: str | None = None
    # Shown only when the life already belongs to this faction or subfaction.
    faction_id: str | None = None
    subfaction_id: str | None = None
    # Shown only when the life has left Civilian.
    requires_joined: bool = False
    # Choosing this sets Current Faction. Merchant and Sect then ask for a house or sect.
    join_faction: str | None = None
    join_subfaction: str | None = None
    affinity: int = 0
    min_affinity: int | None = None
    max_affinity: int | None = None
    # When set, the choice is a fight. The gains apply only if your side wins.
    encounter_id: str | None = None


@dataclass(frozen=True)
class LifeEvent:
    id: str
    title: str
    text: str
    min_age: int
    max_age: int
    choices: tuple[EventChoice, ...]
    requires_art: bool = False
    # When set, the life must already belong to this faction or subfaction.
    faction_id: str | None = None
    subfaction_id: str | None = None
    min_affinity: int | None = None
    max_affinity: int | None = None
    # "low" is extreme evil, "high" is extreme good. Scope is "own" or "other".
    hostility: str | None = None
    hostility_scope: str | None = None


EVENT_LIST = (
    # Infants, ages 1-2.
    LifeEvent(
        id="crib",
        title="The Crib",
        text="You roll in your sleep and the crib rail does not catch you.",
        min_age=1,
        max_age=2,
        choices=(
            EventChoice("Cry until someone lifts you.", health=-1, sense=1),
            EventChoice("Go still and listen for footsteps.", sense=2),
            EventChoice(
                "Tuck your chin and take the fall.",
                body=2,
                perk_id="bone_forging",
            ),
        ),
    ),
    LifeEvent(
        id="first_steps",
        title="First Steps",
        text="Your legs decide they are finished with crawling.",
        min_age=1,
        max_age=2,
        choices=(
            EventChoice("Stumble into the yard and fall often.", body=1, health=-1),
            EventChoice("Sit and watch how the chickens walk.", sense=1, qi=1),
            EventChoice(
                "Keep toddling until the sun is gone.",
                body=1,
                health=1,
                perk_id="long_pulse",
            ),
        ),
    ),
    LifeEvent(
        id="fever_night",
        title="Fever Night",
        text="A fever lights the cottage. Someone presses a bitter cup to your mouth.",
        min_age=1,
        max_age=2,
        choices=(
            EventChoice("Let the fever burn itself out.", health=-2, qi=1),
            EventChoice("Swallow the brew.", health=1, alchemy=1),
            EventChoice(
                "Push the spoiled brew away and chew a clean root.",
                health=1,
                alchemy=2,
                perk_id="cauldron_sense",
            ),
            EventChoice(
                "Breathe until the heat becomes qi.",
                qi=2,
                health=-1,
                perk_id="spirit_well",
            ),
        ),
    ),
    # Children, ages 3-7.
    LifeEvent(
        id="lost_woods",
        title="Lost in the Woods",
        text="A game of hide-and-seek ends when the path behind you is gone.",
        min_age=3,
        max_age=7,
        choices=(
            EventChoice("Follow the creek downhill.", body=1, sense=1),
            EventChoice("Climb a tree and wait to be found.", sense=2),
            EventChoice(
                "Recall the turn you missed and walk it backward.",
                sense=3,
                perk_id="clear_mind",
            ),
            EventChoice(
                "A woodcutter was already looking for you.",
                qi=1,
                body=1,
                perk_id="fate_thread",
            ),
        ),
    ),
    LifeEvent(
        id="herbalist",
        title="The Herbalist's Basket",
        text="A traveling herbalist lets you handle her basket of roots while she bargains.",
        min_age=4,
        max_age=7,
        choices=(
            EventChoice("Sort every root carefully.", alchemy=2),
            EventChoice("Taste a bitter leaf she did not name.", health=-1, sense=2),
            EventChoice(
                "Name the spoiled root before she does.",
                alchemy=3,
                perk_id="cauldron_sense",
            ),
            EventChoice(
                "Buy the rare roots for the stall.",
                alchemy=3,
                qi=1,
                subfaction_id="herb_stall",
            ),
        ),
    ),
    LifeEvent(
        id="shrine_dog",
        title="The Shrine Dog",
        text="The dog at the village shrine stands up when you pass, and it is not wagging.",
        min_age=3,
        max_age=6,
        choices=(
            EventChoice("Offer the bun in your hand.", qi=1),
            EventChoice("Back away without turning around.", sense=1, body=1),
            EventChoice(
                "Breathe until the dog sits.",
                qi=2,
                sense=1,
                perk_id="spirit_well",
            ),
        ),
    ),
    LifeEvent(
        id="bullies",
        title="The Lane",
        text="Older children block the lane and want your shoes.",
        min_age=4,
        max_age=7,
        choices=(
            EventChoice("Fight for them.", health=-1, body=2),
            EventChoice("Leave the shoes and run.", sense=1),
            EventChoice(
                "Stand still. The blows do not bruise.",
                body=2,
                health=1,
                perk_id="bone_forging",
            ),
            EventChoice(
                "Turn it into a dare they are afraid to take.",
                sense=2,
                perk_id="clear_mind",
            ),
        ),
    ),
    LifeEvent(
        id="iron_dummy",
        title="The Iron Dummy",
        text="Older children dare you to strike the iron dummy behind the militia yard.",
        min_age=5,
        max_age=8,
        choices=(
            EventChoice("Hit it until your arms shake.", health=-1, body=2),
            EventChoice("Match your breath to the ringing.", qi=2, sense=1),
            EventChoice(
                "Strike with the bone, not the fist.",
                body=3,
                perk_id="bone_forging",
            ),
        ),
    ),
    LifeEvent(
        id="market_coin",
        title="The Market Coin",
        text="A coin shines in the mud between the cabbage stalls. Nobody is looking down.",
        min_age=5,
        max_age=7,
        choices=(
            EventChoice("Return it to the stall keeper.", sense=2),
            EventChoice("Buy a meat bun and eat it fast.", health=1),
            EventChoice(
                "The owner rewards you for bringing it back.",
                qi=2,
                alchemy=1,
                perk_id="fate_thread",
            ),
            EventChoice(
                "Pay with your house's chop and earn a favor.",
                qi=1,
                alchemy=1,
                faction_id="merchant",
            ),
        ),
    ),
    # Youth, ages 8-12. The art is chosen at the start of age 8.
    LifeEvent(
        id="opening_cycle",
        title="Opening Cycle",
        text="You attempt the opening cycle of {art}.",
        min_age=10,
        max_age=10,
        requires_art=True,
        choices=(
            EventChoice("Force the qi through.", qi=3, health=-1),
            EventChoice("Follow only what the art makes easy.", bonus="art_best"),
            EventChoice(
                "Read the difficult line until it opens.",
                qi=1,
                sense=2,
                perk_id="clear_mind",
            ),
            EventChoice(
                "Let the well under your ribs answer the cycle.",
                qi=3,
                perk_id="spirit_well",
            ),
        ),
    ),
    LifeEvent(
        id="ledger",
        title="The Ledger",
        text="A clerk sits under a canvas awning with an open house book and an extra brush.",
        min_age=12,
        max_age=17,
        choices=(
            EventChoice("Watch how the numbers are written.", sense=1, alchemy=1),
            EventChoice("Sign the house book.", alchemy=1, qi=1, join_faction="merchant"),
            EventChoice(
                "Quote your house's rates and take the contract.",
                alchemy=2,
                qi=1,
                faction_id="merchant",
            ),
        ),
    ),
    LifeEvent(
        id="roof",
        title="Night on the Roof",
        text="You take {art} onto the tiles, where the village cannot see you fail.",
        min_age=8,
        max_age=12,
        requires_art=True,
        choices=(
            EventChoice("Practice until the moon sets.", qi=2, health=-1),
            EventChoice("Climb down and sleep.", health=1),
            EventChoice(
                "Hold a horse stance on the ridge.",
                body=2,
                qi=1,
                perk_id="bone_forging",
            ),
        ),
    ),
    LifeEvent(
        id="physician",
        title="The Wandering Physician",
        text="A physician sets her needles out on a cloth and does not tell you to leave.",
        min_age=8,
        max_age=12,
        choices=(
            EventChoice("Watch her hands and remember them.", alchemy=2, sense=1),
            EventChoice("Offer your wrist to the needles.", health=1, qi=1),
            EventChoice(
                "Point out the herb that does not belong.",
                alchemy=3,
                perk_id="cauldron_sense",
            ),
        ),
    ),
    LifeEvent(
        id="river",
        title="The River Current",
        text="The spring river is high. Someone dares the children to cross where the rope bridge broke.",
        min_age=9,
        max_age=12,
        choices=(
            EventChoice("Swim it.", body=2, health=-1),
            EventChoice("Walk the long bank instead.", sense=1),
            EventChoice(
                "Stay in the cold water until your breath is quiet.",
                health=2,
                body=1,
                perk_id="long_pulse",
            ),
        ),
    ),
    LifeEvent(
        id="recruiter",
        title="The Recruiter's Glance",
        text="A sect recruiter looks over the festival crowd and stops, briefly, on you.",
        min_age=11,
        max_age=12,
        choices=(
            EventChoice("Step forward and bow.", qi=2, sense=1),
            EventChoice("Stay where you are.", sense=2),
            EventChoice(
                "He remembers your face after the crowd moves on.",
                qi=2,
                body=1,
                perk_id="fate_thread",
            ),
            EventChoice(
                "Ask to be taken into a sect.",
                qi=1,
                sense=1,
                join_faction="sect",
            ),
            EventChoice(
                "Greet him as a disciple of your own sect.",
                qi=2,
                sense=1,
                faction_id="sect",
            ),
        ),
    ),
    LifeEvent(
        id="garrison",
        title="The Garrison Notice",
        text="A notice on the militia gate asks for names. The sergeant waits with a brush.",
        min_age=14,
        max_age=18,
        choices=(
            EventChoice("Read it and walk on.", sense=1),
            EventChoice(
                "Give your name to the sergeant.",
                body=2,
                sense=1,
                join_faction="military",
            ),
            EventChoice(
                "Report for the extra watch.",
                body=1,
                sense=2,
                faction_id="military",
            ),
        ),
    ),
    # Adolescents, ages 13-20.
    LifeEvent(
        id="sparrow_nest",
        title="The Sparrow's Nest",
        text="A spirit herb has seeded in a sparrow's nest, high in a dead pine.",
        min_age=13,
        max_age=15,
        choices=(
            EventChoice("Climb for it.", body=1, alchemy=1, health=-1),
            EventChoice("Leave the nest alone.", sense=1),
            EventChoice(
                "The branch breaks. You land, and you still have the herb.",
                body=2,
                alchemy=1,
                perk_id="bone_forging",
            ),
        ),
    ),
    LifeEvent(
        id="bandits",
        title="Bandits on the Road",
        text="Two men with staffs step out of the millet and ask what you are carrying.",
        min_age=13,
        max_age=16,
        choices=(
            EventChoice("Fight.", body=2, health=-2, encounter_id="road_bandits"),
            EventChoice("Slip into the millet and stay down.", sense=2),
            EventChoice(
                "Break a staff across your forearm.",
                body=3,
                health=-1,
                perk_id="bone_forging",
                encounter_id="road_bandits",
            ),
            EventChoice(
                "A pulse of qi startles them off the road.",
                qi=2,
                sense=1,
                perk_id="spirit_well",
            ),
            EventChoice(
                "Show the garrison token.",
                body=1,
                sense=1,
                faction_id="military",
            ),
            EventChoice(
                "Pay them from the house purse.",
                qi=1,
                sense=1,
                faction_id="merchant",
            ),
        ),
    ),
    LifeEvent(
        id="alchemy_shed",
        title="The Alchemy Shed",
        text="The village healer lets you tend a pot, and then she leaves you alone with it.",
        min_age=13,
        max_age=17,
        choices=(
            EventChoice("Stir it exactly as you were told.", alchemy=2),
            EventChoice("Taste the residue on the spoon.", health=-1, alchemy=2, qi=1),
            EventChoice(
                "Bank the fire before the pot blackens.",
                alchemy=3,
                qi=1,
                perk_id="cauldron_sense",
            ),
            EventChoice(
                "Fire the pot the way the furnace taught you.",
                alchemy=3,
                qi=2,
                subfaction_id="crimson_furnace",
            ),
        ),
    ),
    LifeEvent(
        id="poisoned_well",
        title="The Sour Well",
        text="The well water smells wrong after the rain. People are already drinking it.",
        min_age=14,
        max_age=18,
        choices=(
            EventChoice("Haul river water instead.", body=1, health=1),
            EventChoice("Drink a cup to see if they are fussing.", health=-2, qi=1),
            EventChoice(
                "Find the dead snake in the bucket and stop the line.",
                alchemy=2,
                health=2,
                perk_id="cauldron_sense",
            ),
        ),
    ),
    LifeEvent(
        id="mill_duel",
        title="Behind the Mill",
        text="A boy your age wants a fight where the adults will not see it.",
        min_age=15,
        max_age=18,
        choices=(
            EventChoice("Accept.", body=2, health=-1, encounter_id="mill_boy"),
            EventChoice("Refuse, and leave him the story.", sense=1),
            EventChoice(
                "Watch his shoulder and counter once.",
                body=1,
                sense=2,
                perk_id="clear_mind",
                encounter_id="mill_boy",
            ),
            EventChoice(
                "Trade blows until he is the one who quits.",
                body=3,
                health=-1,
                perk_id="bone_forging",
                encounter_id="mill_boy",
            ),
            EventChoice(
                "Answer with the Iron Bell stance.",
                body=2,
                sense=1,
                subfaction_id="iron_bell",
                encounter_id="mill_boy",
            ),
        ),
    ),
    LifeEvent(
        id="winter_vigil",
        title="Winter Vigil",
        text="Thieves have been at the village grain. Someone must sit in the dark and the cold.",
        min_age=16,
        max_age=20,
        choices=(
            EventChoice("Watch until dawn.", body=1, sense=2),
            EventChoice("Sleep in turns, and miss the hour they come.", health=1),
            EventChoice(
                "The cold never reaches your chest.",
                health=2,
                sense=1,
                perk_id="long_pulse",
            ),
        ),
    ),
    LifeEvent(
        id="ancestral_hall",
        title="The Ancestral Hall",
        text="You are told to kneel in the hall until the incense is ash.",
        min_age=17,
        max_age=20,
        choices=(
            EventChoice("Kneel until your legs fail.", qi=2, sense=1),
            EventChoice("Copy the names on the tablets instead.", sense=2),
            EventChoice(
                "The incense smoke answers your breath.",
                qi=3,
                perk_id="spirit_well",
            ),
            EventChoice(
                "Understand one line of the family precept.",
                sense=2,
                qi=1,
                perk_id="clear_mind",
            ),
        ),
    ),
    LifeEvent(
        id="wolf_winter",
        title="Wolf Winter",
        text="A wolf is taking goats. The militia is short one pair of eyes.",
        min_age=18,
        max_age=20,
        choices=(
            EventChoice("Hunt with them.", body=2, health=-1, encounter_id="wolf_hunt"),
            EventChoice("Track it and do not close.", sense=2),
            EventChoice(
                "Outlast it in the snow.",
                health=1,
                body=2,
                perk_id="long_pulse",
            ),
            EventChoice(
                "It steps into the spear you were already holding.",
                body=2,
                qi=1,
                perk_id="fate_thread",
                encounter_id="wolf_hunt",
            ),
            EventChoice(
                "Take the flank. The militia already knows your name.",
                body=2,
                sense=2,
                faction_id="military",
                encounter_id="wolf_hunt",
            ),
        ),
    ),
    LifeEvent(
        id="leave_the_roll",
        title="The Roll Book",
        text="Someone asks whether your name still belongs where it is written.",
        min_age=16,
        max_age=20,
        choices=(
            EventChoice("Keep your place.", qi=1),
            EventChoice(
                "Cross the name out and go home.",
                sense=1,
                join_faction="civilian",
                requires_joined=True,
            ),
        ),
    ),
)

from wuxia_life.adult import ADULT_EVENTS

EVENT_LIST = EVENT_LIST + ADULT_EVENTS
EVENT_BY_ID = {event.id: event for event in EVENT_LIST}

YOUTH_AGE_MIN = 1
YOUTH_AGE_MAX = 20
ADULT_AGE_MIN = 21
ADULT_AGE_MAX = 80


def events_for(character: Character) -> list[LifeEvent]:
    """Events whose ages, faction, affinity, and hostility match this year."""
    matched = []
    for event in EVENT_LIST:
        if not event.min_age <= character.age <= event.max_age:
            continue
        if event.requires_art and not character.art_id:
            continue
        if event.faction_id is not None and event.faction_id != character.faction_id:
            continue
        if event.subfaction_id is not None and event.subfaction_id != character.subfaction_id:
            continue
        if event.min_affinity is not None and character.affinity < event.min_affinity:
            continue
        if event.max_affinity is not None and character.affinity > event.max_affinity:
            continue
        if event.hostility and not faces_hostility(character, event.hostility, event.hostility_scope or ""):
            continue
        matched.append(event)
    return matched


def pick_year_event(character: Character, rng: random.Random | None = None) -> LifeEvent | None:
    """One event for this age, preferring a story the life has not seen yet."""
    if character.age < YOUTH_AGE_MIN or character.age > ADULT_AGE_MAX:
        return None
    pool = events_for(character)
    pinned = [event for event in pool if event.min_age == character.age == event.max_age]
    if pinned:
        pool = pinned
    if not pool:
        return None
    unseen = [event for event in pool if event.id not in character.seen_event_ids]
    chooser = rng.choice if rng is not None else random.choice
    return chooser(unseen or pool)


def visible_choices(event: LifeEvent, character: Character) -> tuple[EventChoice, ...]:
    return tuple(choice for choice in event.choices if _choice_visible(choice, character))


def _choice_visible(choice: EventChoice, character: Character) -> bool:
    if choice.perk_id is not None and choice.perk_id != character.perk_id:
        return False
    if choice.faction_id is not None and choice.faction_id != character.faction_id:
        return False
    if choice.subfaction_id is not None and choice.subfaction_id != character.subfaction_id:
        return False
    if choice.requires_joined and character.faction_id == CIVILIAN:
        return False
    if choice.min_affinity is not None and character.affinity < choice.min_affinity:
        return False
    if choice.max_affinity is not None and character.affinity > choice.max_affinity:
        return False
    return True


def choice_text(choice: EventChoice) -> str:
    prefixes = []
    faction_label = choice_prefix(choice.faction_id, choice.subfaction_id)
    if faction_label:
        prefixes.append(faction_label)
    if choice.perk_id:
        prefixes.append(PERKS[choice.perk_id].name)
    if not prefixes:
        return choice.label
    return f"{', '.join(prefixes)}: {choice.label}"
