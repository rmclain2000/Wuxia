"""Attacks a fighter can choose. Each cultivation art has its own set."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Attack:
    id: str
    name: str
    # Fits the sentence "{name} {verb} {target}."
    verb: str
    physical: float = 0.0
    spiritual: float = 0.0
    # Multiplies the blow's pressure before it is compared with dodge.
    accuracy: float = 1.0


def _attack(
    attack_id: str,
    name: str,
    verb: str,
    physical: float = 0.0,
    spiritual: float = 0.0,
    accuracy: float = 1.0,
) -> Attack:
    return Attack(attack_id, name, verb, physical, spiritual, accuracy)


ART_ATTACKS = {
    "crimson_sun": (
        _attack(
            "sunbrand_palm",
            "Sunbrand Palm",
            "drives a sunbrand palm into",
            physical=0.25,
            spiritual=0.95,
        ),
        _attack(
            "ash_wheel",
            "Ash Wheel",
            "turns an ash wheel through",
            physical=0.6,
            spiritual=0.6,
            accuracy=1.1,
        ),
        _attack(
            "noon_verdict",
            "Noon Verdict",
            "calls a noon verdict down on",
            physical=0.15,
            spiritual=1.4,
            accuracy=0.75,
        ),
    ),
    "earth_bone": (
        _attack("ridge_fist", "Ridge Fist", "drives a ridge fist into", physical=1.05),
        _attack(
            "burial_stamp",
            "Burial Stamp",
            "brings a burial stamp down on",
            physical=1.35,
            accuracy=0.75,
        ),
        _attack(
            "dust_palm",
            "Dust Palm",
            "flings a dust palm at",
            physical=0.5,
            spiritual=0.2,
            accuracy=1.3,
        ),
    ),
    "verdant_cauldron": (
        _attack(
            "splinter_vine",
            "Splinter Vine",
            "sends a splinter vine into",
            physical=0.5,
            spiritual=0.55,
            accuracy=1.05,
        ),
        _attack(
            "bitter_smoke",
            "Bitter Smoke",
            "breathes bitter smoke over",
            spiritual=1.05,
            accuracy=1.25,
        ),
        _attack(
            "sap_strike",
            "Sap Strike",
            "strikes with green sap at",
            physical=0.3,
            spiritual=0.8,
        ),
    ),
    "white_tiger": (
        _attack(
            "tiger_claw",
            "Tiger Claw",
            "rakes a tiger claw across",
            physical=1.15,
            accuracy=1.05,
        ),
        _attack(
            "marrow_needle",
            "Marrow Needle",
            "drives a marrow needle into",
            physical=0.3,
            spiritual=0.85,
            accuracy=1.15,
        ),
        _attack(
            "white_fang",
            "White Fang",
            "cuts with a white fang at",
            physical=1.35,
            spiritual=0.1,
            accuracy=0.85,
        ),
    ),
    "nine_nether": (
        _attack(
            "nether_grasp",
            "Nether Grasp",
            "closes a nether grasp on",
            spiritual=1.15,
        ),
        _attack(
            "cold_meridian",
            "Cold Meridian",
            "presses a cold meridian into",
            physical=0.15,
            spiritual=0.7,
            accuracy=1.3,
        ),
        _attack(
            "drowning_well",
            "Drowning Well",
            "opens a drowning well under",
            spiritual=1.45,
            accuracy=0.7,
        ),
    ),
    "void_step": (
        _attack(
            "empty_step",
            "Empty Step",
            "strikes from an empty step at",
            physical=0.8,
            accuracy=1.45,
        ),
        _attack(
            "falling_measure",
            "Falling Measure",
            "drops a falling measure on",
            physical=0.9,
            spiritual=0.25,
            accuracy=1.15,
        ),
        _attack(
            "unseen_edge",
            "Unseen Edge",
            "touches an unseen edge to",
            physical=0.45,
            spiritual=0.5,
            accuracy=1.5,
        ),
    ),
}

ATTACK_SETS = {
    "mortal": (
        _attack("closed_fist", "Closed Fist", "hits with a closed fist at", physical=1.0),
        _attack("low_kick", "Low Kick", "throws a low kick at", physical=0.75, accuracy=1.2),
        _attack(
            "heavy_swing",
            "Heavy Swing",
            "takes a heavy swing at",
            physical=1.25,
            accuracy=0.8,
        ),
    ),
    "soldier": (
        _attack(
            "spear_thrust",
            "Spear Thrust",
            "thrusts a spear at",
            physical=1.05,
            accuracy=1.1,
        ),
        _attack(
            "shield_bash",
            "Shield Bash",
            "bashes a shield into",
            physical=0.7,
            accuracy=1.15,
        ),
        _attack(
            "formation_strike",
            "Formation Strike",
            "strikes in formation at",
            physical=0.85,
            spiritual=0.2,
        ),
    ),
    "beast": (
        _attack("bite", "Bite", "bites into", physical=1.15),
        _attack("claw", "Claw", "claws", physical=0.9, accuracy=1.2),
        _attack("charge", "Charge", "charges into", physical=1.4, accuracy=0.7),
    ),
}

STYLE_NAMES = {
    "mortal": "Untrained",
    "soldier": "Soldier",
    "beast": "Spirit beast",
}


def attacks_for(art_id: str | None, attacks_id: str = "mortal") -> tuple[Attack, ...]:
    """The art's attacks, or a plain set when the fighter has no art."""
    if art_id in ART_ATTACKS:
        return ART_ATTACKS[art_id]
    return ATTACK_SETS[attacks_id]
