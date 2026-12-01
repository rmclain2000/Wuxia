"""Terminal loop: birth, the perk draft, the years to the age-8 art, and the save."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from wuxia_life.content import (
    ART_AGE,
    ARTS,
    BASE_LIFESPAN,
    DRAFT_SIZE,
    EVENTS,
    PERKS,
    QUIET_AFTER,
    QUIET_BEFORE,
    ROOTS,
)
from wuxia_life.effects import (
    add_gains,
    apply_gains,
    describe_gains,
    event_gains,
    synergy_notes,
    with_art,
    with_perk,
    yearly_gains,
)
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
    character = state.character
    event = EVENTS.get(character.age)
    _print_status(character)
    print()

    if event is not None and character.age == 10 and not character.art_id:
        event = None

    one_time = Gains()
    event_line = ""
    if event is not None:
        art_name = ARTS[character.art_id].name if character.art_id else "your art"
        print(event.title)
        print(event.text.format(art=art_name))
        print()
        for index, choice in enumerate(event.choices, start=1):
            preview = event_gains(character, character.age, index - 1)
            print(f"{index}. {choice.label} ({describe_gains(preview)})")
        print()
        picked = _choose("Choose: ", len(event.choices))
        if picked is None:
            return False
        one_time = event_gains(character, character.age, picked)
        event_line = event.choices[picked].label

    yearly = yearly_gains(character)
    scene = "" if event_line else _quiet_line(character)
    if scene:
        print(scene)
    print(f"Tempering this year: {describe_gains(yearly)}")
    if event_line:
        print(f"The moment itself: {describe_gains(one_time)}")

    apply_gains(character, add_gains(yearly, one_time))
    print(
        f"Now  Qi {character.qi}  Health {character.health}  "
        f"Body {character.body}  Sense {character.sense}  Alchemy {character.alchemy}"
    )

    if scene:
        log = f"Age {character.age}. {scene} Tempering: {describe_gains(yearly)}."
    else:
        log = (
            f"Age {character.age}. {event.title}. {event_line} "
            f"({describe_gains(one_time)}). Tempering: {describe_gains(yearly)}."
        )
    character.log.append(log)

    finished_age = character.age
    character.age += 1
    if finished_age == 12:
        print()
        print("The first road ends here. You may keep aging; sects and tribulations are not written yet.")
    print()
    return _wait_next()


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
    print(
        f"Qi {character.qi}   Health {character.health}   Body {character.body}   "
        f"Sense {character.sense}   Alchemy {character.alchemy}"
    )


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
