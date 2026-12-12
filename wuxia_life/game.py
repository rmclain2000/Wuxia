"""Twelve-year prologue: three stages a year, then a finished character."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from wuxia_life.attacks import attacks_for
from wuxia_life.combat import combat_profile, describe_weights, format_profile
from wuxia_life.content import (
    ART_AGE,
    ARTS,
    BASE_LIFESPAN,
    DRAFT_SIZE,
    FINAL_YEAR,
    PERKS,
    ROOTS,
    STAGES_PER_YEAR,
    TRAITS,
)
from wuxia_life.factions import (
    INVITATIONS,
    SUBFACTION_FACTIONS,
    affinity_label,
    assign_faction,
    format_faction,
    subfactions_for,
)
from wuxia_life.effects import (
    add_gains,
    apply_gains,
    choice_gains,
    describe_gains,
    synergy_notes,
    with_art,
    with_perk,
    yearly_gains,
)
from wuxia_life.events import (
    EVENT_BY_ID,
    choice_text,
    pick_year_event,
    visible_choices,
)
from wuxia_life.fight import ENCOUNTERS, build_encounter, run_fight
from wuxia_life.model import Character, GameState, Gains
from wuxia_life.save import SAVE_PATH, load_game, save_game


SAVE_ERRORS = (json.JSONDecodeError, OSError, KeyError, TypeError, ValueError)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Text wuxia life sim")
    parser.add_argument("--save", type=Path, default=SAVE_PATH, help="Path to the life save")
    args = parser.parse_args(argv)
    play(args.save)


def play(save_path: Path) -> None:
    if save_path.exists():
        try:
            existing = load_game(save_path)
        except SAVE_ERRORS as exc:
            print(f"The save could not be read ({exc}).")
            print("1. New life, replacing that file")
            print("2. Leave it alone")
            if _choose("> ", 2) != 0:
                return
        else:
            print("A life is already written in the save.")
            print("1. Continue")
            print("2. New life")
            choice = _choose("> ", 2)
            if choice is None:
                return
            if choice == 0:
                _run(existing, save_path)
                return
            print()

    state = _new_life()
    if state is None:
        return
    _run(state, save_path)


def _new_life() -> GameState | None:
    print("WUXIA LIFE")
    print("Twelve years. Three turns in each. Then the real road.")
    print()
    name = ""
    while not name:
        entered = _ask("Name your cultivator: ")
        if entered is None:
            return None
        name = entered.strip()
        if not name:
            print("A nameless life cannot be recorded.")
    root = random.choice(ROOTS)
    offer = random.sample(list(PERKS), DRAFT_SIZE)
    character = Character(name=name, spiritual_root=root, lifespan=BASE_LIFESPAN)
    return GameState(phase="perk_draft", character=character, perk_offer=offer)


def _run(state: GameState, save_path: Path) -> None:
    if state.phase == "complete":
        _print_created(state.character)
        return
    while state.phase != "complete":
        character = state.character
        if state.phase == "perk_draft":
            if not _draft_perk(state):
                _save_and_stop(state, save_path)
                return
            state.phase = "play"
            character.age = 1
            state.stage = 1
            save_game(state, save_path)
            continue

        if state.phase == "art_draft":
            if not _draft_art(state):
                _save_and_stop(state, save_path)
                return
            state.phase = "play"
            state.stage = 2
            save_game(state, save_path)
            continue

        if state.phase == "faction":
            if not _choose_faction(state):
                _save_and_stop(state, save_path)
                return
            state.phase = "play"
            state.stage = 2
            save_game(state, save_path)
            continue

        if character.age > FINAL_YEAR:
            state.phase = "complete"
            break

        if character.age == ART_AGE and state.stage == 1 and character.art_id is None:
            state.phase = "art_draft"
            state.art_offer = random.sample(list(ARTS), DRAFT_SIZE)
            save_game(state, save_path)
            continue

        if character.age == FINAL_YEAR and state.stage == 1:
            state.phase = "faction"
            save_game(state, save_path)
            continue

        if not _play_stage(state):
            _save_and_stop(state, save_path)
            return
        save_game(state, save_path)

    _print_created(state.character)


def _draft_perk(state: GameState) -> bool:
    character = state.character
    if len(state.perk_offer) != DRAFT_SIZE:
        state.perk_offer = random.sample(list(PERKS), DRAFT_SIZE)
    print()
    print("The midwife says the root aloud. The room goes quiet around it.")
    print(f"{character.name} is born with a {character.spiritual_root} spiritual root.")
    print("Three gifts are in the room. One of them stays.")
    print()
    for index, perk_id in enumerate(state.perk_offer, start=1):
        perk = PERKS[perk_id]
        gains = yearly_gains(with_perk(character, perk_id))
        print(f"{index}. {perk.name}")
        print(f"   {perk.summary}")
        if perk.lifespan:
            print(f"   Once: Lifespan +{perk.lifespan}")
        print(f"   Each year: {describe_gains(gains)}")
        print(f"   Combat: {describe_weights(perk.weights)}")
        print()
    choice = _choose("Choose a perk: ", DRAFT_SIZE)
    if choice is None:
        return False
    perk = PERKS[state.perk_offer[choice]]
    character.perk_id = perk.id
    character.lifespan = BASE_LIFESPAN + perk.lifespan
    character.log.append(f"Birth. {character.spiritual_root} root. Perk: {perk.name}.")
    print(f"You take {perk.name}. It settles behind the ribs and does not leave.")
    return True


def _draft_art(state: GameState) -> bool:
    character = state.character
    if len(state.art_offer) != DRAFT_SIZE:
        state.art_offer = random.sample(list(ARTS), DRAFT_SIZE)
    print()
    print("Year 8 opens on a stranger in the yard, waiting out the rain.")
    print(f"A wandering cultivator watches {character.name} breathe,")
    print("then unrolls three manuals. One of them will be this life's art.")
    print()
    for index, art_id in enumerate(state.art_offer, start=1):
        art = ARTS[art_id]
        gains = yearly_gains(with_art(character, art_id))
        print(f"{index}. {art.name}  ({art.element})")
        print(f"   {art.summary}")
        print(f"   Each year: {describe_gains(gains)}")
        print(f"   Combat: {describe_weights(art.weights)}")
        attack_names = ", ".join(attack.name for attack in attacks_for(art.id))
        print(f"   Attacks: {attack_names}")
        for note in synergy_notes(character, art_id):
            print(f"   {note}")
        print()
    choice = _choose("Choose an art: ", DRAFT_SIZE)
    if choice is None:
        return False
    art = ARTS[state.art_offer[choice]]
    character.art_id = art.id
    character.log.append(f"Age {character.age}. Art: {art.name}.")
    print(f"You accept {art.name}. The stranger is gone before the tea cools.")
    return True


def _play_stage(state: GameState) -> bool:
    character = state.character
    event = _year_event(state)
    _print_status(character)
    print()
    print(f"Year {character.age}, {_season(state.stage)}.")
    if event is None:
        print("The days pass without a story willing to stop for you.")
        _advance_stage(state)
        return True

    art_name = ARTS[character.art_id].name if character.art_id else "your art"
    choices = visible_choices(event, character)
    print(event.title)
    print(event.text.format(art=art_name, name=character.name, faction=format_faction(character)))
    print()
    for index, choice in enumerate(choices, start=1):
        preview = choice_gains(character, choice)
        print(f"{index}. {choice_text(choice)} ({_choice_preview(choice, preview)})")
    print()
    picked = _choose("Choose: ", len(choices))
    if picked is None:
        return False
    chosen = choices[picked]
    fight = None
    if chosen.encounter_id:
        fight = _resolve_fight(character, chosen.encounter_id)
        if fight is None:
            return False
    if _needs_subfaction(chosen):
        _offer_subfactions(state, chosen.join_faction)
        if not _choose_subfaction(state):
            return False
    elif chosen.join_faction:
        _announce_faction(character, chosen.join_faction, None)

    one_time, event_line = _choice_outcome(character, chosen, fight)
    if fight == "lost":
        print("You hit the ground. Whatever that choice promised leaves with the winner.")
    elif chosen.after:
        print(chosen.after)
    print(f"The moment itself: {describe_gains(one_time)}")
    apply_gains(character, one_time)
    _learn_trait(character, chosen.learn)
    if event.id not in character.seen_event_ids:
        character.seen_event_ids.append(event.id)
    state.year_event_id = None
    character.log.append(
        f"Year {character.age}, {_season(state.stage)}. {event.title}. {event_line} ({describe_gains(one_time)})."
    )
    _advance_stage(state)
    return True


def _advance_stage(state: GameState) -> None:
    if state.stage < STAGES_PER_YEAR:
        state.stage += 1
        print()
        return
    character = state.character
    yearly = yearly_gains(character)
    print(f"The year turns. Tempering: {describe_gains(yearly)}.")
    apply_gains(character, yearly)
    character.log.append(f"Year {character.age} closes. Tempering: {describe_gains(yearly)}.")
    if character.age == FINAL_YEAR:
        state.phase = "complete"
    else:
        character.age += 1
        state.stage = 1
    print()


def _choose_faction(state: GameState) -> bool:
    if state.pending_join_faction:
        return _choose_subfaction(state)
    character = state.character
    _print_status(character)
    print()
    print(f"Year {character.age}, {_season(1)}.")
    print("Four roads have sent someone to the gate. They have compared notes.")
    print("A road with a bar stays shut until your life can meet it.")
    print()
    for index, invitation in enumerate(INVITATIONS, start=1):
        print(f"{index}. {format_faction(_preview_faction(invitation.faction_id))} ({invitation.requirement})")
        print(f"   {invitation.pitch}")
        if not invitation.available(character):
            current = getattr(character, invitation.stat)
            print(f"   Shut. Yours is {current}.")
        print()
    picked = _choose("Choose a road: ", len(INVITATIONS))
    if picked is None:
        return False
    invitation = INVITATIONS[picked]
    if not invitation.available(character):
        print(f"That road is shut. It opens at {invitation.requirement}.")
        print()
        return _choose_faction(state)
    if invitation.faction_id in SUBFACTION_FACTIONS:
        state.pending_choice_label = invitation.faction_id
        _offer_subfactions(state, invitation.faction_id)
        if not _choose_subfaction(state):
            return False
    else:
        _announce_faction(character, invitation.faction_id, None)
    print(invitation.after)
    character.log.append(f"Year 12. Faction: {format_faction(character)}.")
    return True


def _preview_faction(faction_id: str) -> Character:
    return Character(name="", spiritual_root="Mixed", faction_id=faction_id)


def _needs_subfaction(choice) -> bool:
    return choice.join_faction in SUBFACTION_FACTIONS


def _offer_subfactions(state: GameState, faction_id: str) -> None:
    if len(state.subfaction_offer) == DRAFT_SIZE and state.pending_join_faction == faction_id:
        return
    pool = [item.id for item in subfactions_for(faction_id)]
    state.pending_join_faction = faction_id
    state.subfaction_offer = random.sample(pool, DRAFT_SIZE)


def _choose_subfaction(state: GameState) -> bool:
    from wuxia_life.factions import SUBFACTIONS

    options = [SUBFACTIONS[item_id] for item_id in state.subfaction_offer]
    noun = "sect" if state.pending_join_faction == "sect" else "house"
    print()
    print(f"The road splits. Three {noun}s will take a name, and only one can have yours.")
    print()
    for index, subfaction in enumerate(options, start=1):
        print(f"{index}. {subfaction.name}")
        print(f"   {subfaction.summary}")
        print()
    picked = _choose(f"Choose a {noun}: ", len(options))
    if picked is None:
        return False
    chosen = options[picked]
    _announce_faction(state.character, state.pending_join_faction, chosen.id)
    print(f"{chosen.summary} The seal they press is still warm.")
    state.pending_join_faction = None
    state.pending_choice_label = None
    state.subfaction_offer = []
    return True


def _announce_faction(character: Character, faction_id: str, subfaction_id: str | None) -> None:
    changed = assign_faction(character, faction_id, subfaction_id)
    if changed:
        print(f"You are now {changed}.")


def _choice_by_label(event, label: str):
    for choice in event.choices:
        if choice.label == label:
            return choice
    raise KeyError(label)


def _year_event(state: GameState):
    character = state.character
    if state.year_event_id:
        pending = EVENT_BY_ID.get(state.year_event_id)
        if pending is not None and pending.min_age <= character.age <= pending.max_age:
            if pending.stage in {None, state.stage} and (not pending.requires_art or character.art_id):
                return pending
    event = pick_year_event(character, stage=state.stage)
    state.year_event_id = None if event is None else event.id
    return event


def _season(stage: int) -> str:
    return {1: "Spring", 2: "High Summer", 3: "First Frost"}.get(stage, "the turning")


def _learn_trait(character: Character, trait_id: str | None) -> None:
    if not trait_id or trait_id in character.traits:
        return
    character.traits.append(trait_id)
    trait = TRAITS[trait_id]
    print(f"You pick up {trait.name}. {trait.summary}.")


def _save_and_stop(state: GameState, save_path: Path) -> None:
    save_game(state, save_path)
    print("Saved.")


def _print_created(character: Character) -> None:
    print()
    print("The prologue closes. What follows is not written yet.")
    _print_status(character)
    print()


def _print_status(character: Character) -> None:
    perk = PERKS[character.perk_id].name if character.perk_id else "none"
    art = ARTS[character.art_id].name if character.art_id else "none"
    print()
    print(f"Year {character.age}  |  {character.name}")
    print(f"Root: {character.spiritual_root}    Perk: {perk}")
    print(f"Art: {art}    Lifespan: {character.lifespan}")
    print(f"Faction: {format_faction(character)}")
    print(
        f"Qi {character.qi}   Health {character.health}   Body {character.body}   "
        f"Sense {character.sense}   Alchemy {character.alchemy}"
    )
    print(f"Affinity {character.affinity:+d}, {affinity_label(character.affinity)}")
    if character.traits:
        names = ", ".join(TRAITS[trait_id].name for trait_id in character.traits)
        print(f"Traits: {names}")
    attack_names = ", ".join(attack.name for attack in attacks_for(character.art_id))
    print(f"Attacks: {attack_names}")
    for line in format_profile(combat_profile(character)):
        print(line)


def _choice_preview(choice, preview: Gains) -> str:
    reward = describe_gains(preview)
    if choice.encounter_id:
        return f"a fight; if you win: {reward}"
    return reward


def _choice_outcome(character: Character, choice, fight: str | None) -> tuple[Gains, str]:
    line = choice_text(choice)
    if fight == "lost":
        return Gains(), f"{line} Your side is defeated."
    if fight == "won":
        line = f"{line} Your side wins."
    return choice_gains(character, choice), line


def _resolve_fight(character: Character, encounter_id: str) -> str | None:
    encounter = ENCOUNTERS[encounter_id]
    fighters = build_encounter(encounter, character)
    print()
    result = run_fight(
        fighters,
        rng=random.Random(),
        chooser=_player_decision,
        intro=encounter.intro,
    )
    print()
    if result is None:
        return None
    return "won" if result.player_won else "lost"


def _player_decision(fighter, foes):
    print(f"{fighter.name}'s turn.  HP {fighter.hp:.1f}")
    if len(foes) == 1:
        target = foes[0]
        print(f"Against {target.name}.  HP {target.hp:.1f}")
    else:
        print("Who do you strike?")
        for index, foe in enumerate(foes, start=1):
            print(f"{index}. {foe.name}  HP {foe.hp:.1f}")
        picked = _choose("Target: ", len(foes))
        if picked is None:
            return None
        target = foes[picked]
    print("Which attack?")
    for index, attack in enumerate(fighter.attacks, start=1):
        print(
            f"{index}. {attack.name}  "
            f"(physical {attack.physical:.2f}, spiritual {attack.spiritual:.2f}, "
            f"accuracy {attack.accuracy:.2f})"
        )
    picked = _choose("Attack: ", len(fighter.attacks))
    if picked is None:
        return None
    print()
    return fighter.attacks[picked], target


def _wait_next() -> bool:
    entered = _ask("[Enter] next year    [q] save and quit\n> ")
    return entered is not None and entered.lower() != "q"


def _choose(prompt: str, count: int) -> int | None:
    while True:
        entered = _ask(prompt)
        if entered is None or entered.lower() == "q":
            return None
        if entered.isdigit() and 1 <= int(entered) <= count:
            return int(entered) - 1
        print(f"Enter a number from 1 to {count}, or q to save and quit.")


def _ask(prompt: str) -> str | None:
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return None


if __name__ == "__main__":
    main()
