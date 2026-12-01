"""Terminal loop: birth, the drafts, the years, and the save."""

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
    PERKS,
    QUIET_AFTER,
    QUIET_BEFORE,
    ROOTS,
)
from wuxia_life.factions import (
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
    YOUTH_AGE_MAX,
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
    print("A mortal childhood. One perk. One art.")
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
    while True:
        if state.phase == "perk_draft":
            if not _draft_perk(state):
                save_game(state, save_path)
                print("Saved.")
                return
            state.phase = "play"
            save_game(state, save_path)

        if state.phase == "art_draft":
            if not _draft_art(state):
                save_game(state, save_path)
                print("Saved.")
                return
            state.phase = "play"
            save_game(state, save_path)

        character = state.character
        if character.age == ART_AGE and character.art_id is None:
            state.phase = "art_draft"
            state.art_offer = random.sample(list(ARTS), DRAFT_SIZE)
            save_game(state, save_path)
            continue

        if not _play_year(state):
            save_game(state, save_path)
            print("Saved.")
            return
        save_game(state, save_path)


def _draft_perk(state: GameState) -> bool:
    character = state.character
    if len(state.perk_offer) != DRAFT_SIZE:
        state.perk_offer = random.sample(list(PERKS), DRAFT_SIZE)
    print()
    print(f"{character.name} is born with a {character.spiritual_root} spiritual root.")
    print("Three gifts mark this life. Choose one. It stays for the rest of this life.")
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
    print(f"You take {perk.name}.")
    return True


def _draft_art(state: GameState) -> bool:
    character = state.character
    if len(state.art_offer) != DRAFT_SIZE:
        state.art_offer = random.sample(list(ARTS), DRAFT_SIZE)
    print()
    print(f"Age {character.age}. A wandering cultivator watches {character.name} breathe,")
    print("then unrolls three manuals. One of them will be this life's cultivation art.")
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
    print(f"You accept {art.name}.")
    return True


def _play_year(state: GameState) -> bool:
    if state.pending_join_faction:
        event = EVENT_BY_ID[state.year_event_id]
        chosen = _choice_by_label(event, state.pending_choice_label)
        _print_status(state.character)
        if not _choose_subfaction(state):
            return False
        return _complete_year(state, event, chosen)

    character = state.character
    event = _year_event(state)
    _print_status(character)
    print()

    chosen = None
    fight = None
    if event is not None:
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
        if chosen.encounter_id:
            fight = _resolve_fight(character, chosen.encounter_id)
            if fight is None:
                return False
        if _needs_subfaction(chosen):
            _offer_subfactions(state, chosen)
            if not _choose_subfaction(state):
                return False
        elif chosen.join_faction:
            _announce_faction(character, chosen.join_faction, chosen.join_subfaction)

    return _complete_year(state, event, chosen, fight)


def _complete_year(state: GameState, event, chosen, fight: str | None = None) -> bool:
    character = state.character
    one_time = Gains()
    event_line = ""
    faction_line = ""
    if chosen is not None:
        one_time, event_line = _choice_outcome(character, chosen, fight)
        if chosen.join_faction:
            faction_line = format_faction(character)
        if event.id not in character.seen_event_ids:
            character.seen_event_ids.append(event.id)
        state.year_event_id = None

    yearly = yearly_gains(character)
    scene = "" if event_line else _quiet_line(character)
    if scene:
        print(scene)
    print(f"Tempering this year: {describe_gains(yearly)}")
    if event_line:
        if fight == "lost":
            print("The moment itself: your side is defeated, so the reward is lost.")
        else:
            print(f"The moment itself: {describe_gains(one_time)}")
    if faction_line and chosen is not None and chosen.join_faction:
        print(f"Faction: {faction_line}")

    apply_gains(character, add_gains(yearly, one_time))
    print(
        f"Now  Qi {character.qi}  Health {character.health}  "
        f"Body {character.body}  Sense {character.sense}  Alchemy {character.alchemy}  "
        f"Affinity {character.affinity:+d}"
    )

    if scene:
        log = f"Age {character.age}. {scene} Tempering: {describe_gains(yearly)}."
    else:
        log = (
            f"Age {character.age}. {event.title}. {event_line} "
            f"({describe_gains(one_time)}). Tempering: {describe_gains(yearly)}."
        )
        if chosen is not None and chosen.join_faction:
            log += f" Faction: {faction_line}."
    character.log.append(log)

    finished_age = character.age
    character.age += 1
    if finished_age == YOUTH_AGE_MAX:
        print()
        print("The village years end. From here, your faction and your affinity decide who will have you.")
    print()
    return _wait_next()


def _needs_subfaction(choice) -> bool:
    return choice.join_faction in SUBFACTION_FACTIONS and not choice.join_subfaction


def _offer_subfactions(state: GameState, choice) -> None:
    if len(state.subfaction_offer) == DRAFT_SIZE and state.pending_join_faction == choice.join_faction:
        return
    pool = [item.id for item in subfactions_for(choice.join_faction)]
    state.pending_join_faction = choice.join_faction
    state.pending_choice_label = choice.label
    state.subfaction_offer = random.sample(pool, DRAFT_SIZE)


def _choose_subfaction(state: GameState) -> bool:
    from wuxia_life.factions import SUBFACTIONS

    options = [SUBFACTIONS[item_id] for item_id in state.subfaction_offer]
    noun = "sect" if state.pending_join_faction == "sect" else "house"
    print()
    print(f"Three {noun}s will take your name. Choose one.")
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
            if not pending.requires_art or character.art_id:
                return pending
    event = pick_year_event(character)
    state.year_event_id = None if event is None else event.id
    return event


def _quiet_line(character: Character) -> str:
    if character.art_id:
        art_name = ARTS[character.art_id].name
        years_with_art = character.age - ART_AGE
        line = QUIET_AFTER[years_with_art % len(QUIET_AFTER)]
        return line.format(art=art_name)
    return QUIET_BEFORE.get(
        character.age,
        "You keep the same breath until the day is gone.",
    )


def _print_status(character: Character) -> None:
    perk = PERKS[character.perk_id].name if character.perk_id else "none"
    art = ARTS[character.art_id].name if character.art_id else "none"
    print()
    print(f"Age {character.age}  |  {character.name}")
    print(f"Root: {character.spiritual_root}    Perk: {perk}")
    print(f"Art: {art}    Lifespan: {character.lifespan}")
    print(f"Faction: {format_faction(character)}")
    print(
        f"Qi {character.qi}   Health {character.health}   Body {character.body}   "
        f"Sense {character.sense}   Alchemy {character.alchemy}"
    )
    print(f"Affinity {character.affinity:+d}, {affinity_label(character.affinity)}")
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
