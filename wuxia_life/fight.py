"""Turn-based fights.

Current HP starts at the fighter's max HP and is spent only for this fight.
Higher initiative acts first. A side loses when every fighter on it is at 0 HP.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from wuxia_life.attacks import STYLE_NAMES, Attack, attacks_for
from wuxia_life.combat import CombatProfile, combat_profile
from wuxia_life.content import ARTS
from wuxia_life.model import Character


PLAYER_SIDE = "player"
ENEMY_SIDE = "enemy"
MAX_ROUNDS = 40
# A rating is the fighter's full strength. One blow spends only part of it,
# so a peer fight takes more than a single exchange.
DAMAGE_SCALE = 0.22


@dataclass
class Fighter:
    name: str
    side: str
    profile: CombatProfile
    hp: float
    attacks: tuple[Attack, ...]
    order: int
    controlled: bool = False
    style: str = ""


@dataclass(frozen=True)
class FightResult:
    player_won: bool


@dataclass(frozen=True)
class Opponent:
    name: str
    art_id: str | None = None
    attacks_id: str = "mortal"
    perk_id: str | None = None
    side: str = ENEMY_SIDE
    # Fractions of the player's current stats, so a late-life fight stays close.
    qi: float = 0.8
    health: float = 0.8
    body: float = 0.8
    sense: float = 0.8


@dataclass(frozen=True)
class Encounter:
    id: str
    intro: str
    opponents: tuple[Opponent, ...]


def blow(attacker: CombatProfile, defender: CombatProfile, attack: Attack) -> tuple[float, float]:
    """Hit chance, then the damage a landed blow deals.

    Chance is pressure / (pressure + dodge). Equal pressure and dodge is an even
    chance. Each part of a landed blow soaks through its own block:
    raw * raw / (raw + block). Equal block cuts that part in half. That result is
    scaled down so one exchange is not the whole fight. A landed blow with any
    force still deals at least half a point.
    """
    physical = attacker.physical_attack * attack.physical
    spiritual = attacker.spiritual_attack * attack.spiritual
    pressure = max(1.0, (physical + spiritual) * attack.accuracy)
    chance = pressure / (pressure + defender.dodge)
    damage = _soaked(physical, defender.physical_block) + _soaked(spiritual, defender.spiritual_block)
    damage *= DAMAGE_SCALE
    if physical + spiritual > 0:
        damage = max(damage, 0.5)
    return chance, damage


def expected_damage(attacker: Fighter, defender: Fighter, attack: Attack) -> float:
    chance, damage = blow(attacker.profile, defender.profile, attack)
    return chance * damage


def choose_best(fighter: Fighter, foes: tuple[Fighter, ...]) -> tuple[Attack, Fighter]:
    """The attack and target with the best chance to put someone down."""
    best: tuple[Attack, Fighter] | None = None
    best_key: tuple | None = None
    for attack_index, attack in enumerate(fighter.attacks):
        for foe_index, foe in enumerate(foes):
            expected = expected_damage(fighter, foe, attack)
            key = (
                expected + 1e-6 >= foe.hp,
                expected,
                -foe.hp,
                -attack_index,
                -foe_index,
            )
            if best_key is None or key > best_key:
                best_key = key
                best = (attack, foe)
    if best is None:
        raise ValueError(f"{fighter.name} has no attack to choose")
    return best


def fighter_from_character(
    character: Character,
    side: str,
    order: int,
    controlled: bool = False,
    attacks_id: str = "mortal",
) -> Fighter:
    profile = combat_profile(character)
    if character.art_id in ARTS:
        style = ARTS[character.art_id].name
        attacks = attacks_for(character.art_id)
    else:
        style = STYLE_NAMES[attacks_id]
        attacks = attacks_for(None, attacks_id)
    return Fighter(
        name=character.name,
        side=side,
        profile=profile,
        hp=round(profile.max_hp, 1),
        attacks=attacks,
        order=order,
        controlled=controlled,
        style=style,
    )


def build_encounter(encounter: Encounter, character: Character) -> list[Fighter]:
    fighters = [fighter_from_character(character, PLAYER_SIDE, 0, controlled=True)]
    for index, opponent in enumerate(encounter.opponents, start=1):
        npc = _character_for(opponent, character)
        fighters.append(
            fighter_from_character(
                npc,
                opponent.side,
                index,
                controlled=False,
                attacks_id=opponent.attacks_id,
            )
        )
    return fighters


def run_fight(
    fighters: list[Fighter],
    rng: random.Random,
    chooser,
    intro: str = "",
    output=print,
) -> FightResult | None:
    """Fight until one side is at 0 HP. A chooser that returns None stops the fight."""

    def say(text: str = "") -> None:
        output(text)

    if intro:
        say(intro)
        say()
    for fighter in fighters:
        side = "Your side" if fighter.side == PLAYER_SIDE else "The other side"
        say(f"{fighter.name}. {fighter.style}. {side}. HP {fighter.hp:.1f}")
    say()

    order = tuple(sorted(fighters, key=lambda fighter: (-fighter.profile.initiative, fighter.order)))
    for round_index in range(MAX_ROUNDS):
        defeated = _defeated_side(fighters)
        if defeated is not None:
            return _finish(defeated, say)
        if round_index:
            say()
        for fighter in order:
            if fighter.hp <= 0:
                continue
            foes = tuple(item for item in fighters if item.side != fighter.side and item.hp > 0)
            if not foes:
                break
            if fighter.controlled:
                decision = chooser(fighter, foes)
                if decision is None:
                    return None
            else:
                decision = choose_best(fighter, foes)
            attack, target = decision
            _resolve_blow(fighter, target, attack, rng, say)
            defeated = _defeated_side(fighters)
            if defeated is not None:
                return _finish(defeated, say)
        defeated = _defeated_side(fighters)
        if defeated is not None:
            return _finish(defeated, say)
    return _break_off(fighters, say)


def _resolve_blow(attacker: Fighter, target: Fighter, attack: Attack, rng: random.Random, say) -> None:
    chance, damage = blow(attacker.profile, target.profile, attack)
    if rng.random() >= chance:
        say(f"{target.name} dodges {attacker.name}'s {attack.name}.")
        return
    before = target.hp
    target.hp = max(0.0, round(before - damage, 1))
    lost = round(before - target.hp, 1)
    if lost <= 0:
        say(f"{attacker.name} {attack.verb} {target.name}, and it does nothing.")
        return
    say(
        f"{attacker.name} {attack.verb} {target.name}. "
        f"{lost:.1f} damage. {target.name} has {target.hp:.1f} left."
    )
    if target.hp <= 0:
        say(f"{target.name} can no longer fight.")


def _defeated_side(fighters: list[Fighter]) -> str | None:
    for side in (PLAYER_SIDE, ENEMY_SIDE):
        members = [fighter for fighter in fighters if fighter.side == side]
        if members and all(fighter.hp <= 0 for fighter in members):
            return side
    return None


def _finish(defeated: str, say) -> FightResult:
    if defeated == PLAYER_SIDE:
        say("Your side is down.")
        return FightResult(False)
    say("The other side is down.")
    return FightResult(True)


def _break_off(fighters: list[Fighter], say) -> FightResult:
    player_hp = sum(fighter.hp for fighter in fighters if fighter.side == PLAYER_SIDE)
    enemy_hp = sum(fighter.hp for fighter in fighters if fighter.side == ENEMY_SIDE)
    if player_hp > enemy_hp:
        say("The fight breaks off. Your side still holds the field.")
        return FightResult(True)
    say("The fight breaks off. Your side gives ground.")
    return FightResult(False)


def _character_for(opponent: Opponent, player: Character) -> Character:
    return Character(
        name=opponent.name,
        spiritual_root="Mixed",
        perk_id=opponent.perk_id,
        art_id=opponent.art_id,
        qi=_scaled(player.qi, opponent.qi, 2),
        health=_scaled(player.health, opponent.health, 6),
        body=_scaled(player.body, opponent.body, 2),
        sense=_scaled(player.sense, opponent.sense, 1),
    )


def _scaled(value: int, fraction: float, floor: int) -> int:
    return max(floor, int(round(value * fraction)))


def _soaked(raw: float, block: float) -> float:
    if raw <= 0:
        return 0.0
    return raw * raw / (raw + max(0.0, block))


ENCOUNTERS = {
    "road_bandits": Encounter(
        "road_bandits",
        "They raise the staffs.",
        (
            Opponent("Staff Bandit", attacks_id="mortal", qi=0.78, health=0.85, body=0.85, sense=0.7),
            Opponent("Millet Bandit", attacks_id="mortal", qi=0.72, health=0.8, body=0.8, sense=0.65),
        ),
    ),
    "mill_boy": Encounter(
        "mill_boy",
        "He squares up behind the mill.",
        (Opponent("Mill Boy", attacks_id="mortal", qi=0.95, health=1.0, body=1.0, sense=0.85),),
    ),
    "wolf_hunt": Encounter(
        "wolf_hunt",
        "The wolf comes out of the snow. A militiaman is still with you.",
        (
            Opponent("Militiaman", attacks_id="soldier", side=PLAYER_SIDE, qi=0.35, health=0.4, body=0.4, sense=0.35),
            Opponent("Wolf", attacks_id="beast", qi=0.35, health=1.35, body=1.45, sense=0.75),
        ),
    ),
    "caravan_bandits": Encounter(
        "caravan_bandits",
        "Two bandits hold the road. One driver is still on his feet.",
        (
            Opponent("Driver", attacks_id="mortal", side=PLAYER_SIDE, qi=0.4, health=0.45, body=0.4, sense=0.35),
            Opponent("Lead Bandit", attacks_id="mortal", qi=0.8, health=0.85, body=0.9, sense=0.7),
            Opponent("Rear Bandit", attacks_id="mortal", qi=0.75, health=0.8, body=0.85, sense=0.65),
        ),
    ),
    "sword_rival": Encounter(
        "sword_rival",
        "The rival raises a blade and waits.",
        (
            Opponent(
                "Hall Rival",
                art_id="white_tiger",
                qi=1.05,
                health=1.05,
                body=1.1,
                sense=1.0,
            ),
        ),
    ),
    "marsh_beast": Encounter(
        "marsh_beast",
        "The beast leaves the goats and comes for you.",
        (Opponent("Marsh Beast", attacks_id="beast", qi=0.4, health=1.35, body=1.5, sense=0.65),),
    ),
    "azure_demon": Encounter(
        "azure_demon",
        "The thing named in the edict is waiting in the hills.",
        (Opponent("Hill Demon", art_id="nine_nether", qi=1.2, health=0.9, body=0.7, sense=1.1),),
    ),
    "righteous_blades": Encounter(
        "righteous_blades",
        "A soldier and a sword disciple block the street.",
        (
            Opponent("Righteous Soldier", attacks_id="soldier", qi=0.8, health=0.85, body=0.85, sense=0.7),
            Opponent("Sword Disciple", art_id="white_tiger", qi=0.95, health=0.9, body=0.95, sense=0.85),
        ),
    ),
    "salt_convoy": Encounter(
        "salt_convoy",
        "Smugglers and a furnace cultivator step off the wagons.",
        (
            Opponent("Salt Smuggler", attacks_id="mortal", qi=0.7, health=0.8, body=0.85, sense=0.6),
            Opponent("Furnace Agent", art_id="crimson_sun", qi=0.9, health=0.85, body=0.7, sense=0.8),
        ),
    ),
    "own_people": Encounter(
        "own_people",
        "Two of your own come to drag you down.",
        (
            Opponent("Enforcer", attacks_id="mortal", qi=0.65, health=0.7, body=0.75, sense=0.55),
            Opponent("Furnace Hand", art_id="crimson_sun", qi=0.8, health=0.7, body=0.6, sense=0.65),
        ),
    ),
    "messenger": Encounter(
        "messenger",
        "The messenger reaches for a weapon.",
        (Opponent("Messenger", attacks_id="soldier", qi=0.9, health=0.95, body=0.9, sense=0.8),),
    ),
}
