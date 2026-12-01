"""Read and write the single life save."""

import json
from pathlib import Path

from wuxia_life.content import ARTS, PERKS
from wuxia_life.events import EVENT_BY_ID
from wuxia_life.model import Character, GameState

SAVE_PATH = Path(__file__).resolve().parent.parent / "saves" / "life.json"


def save_game(state: GameState, path: Path = SAVE_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": state.version,
        "phase": state.phase,
        "perk_offer": list(state.perk_offer),
        "art_offer": list(state.art_offer),
        "year_event_id": state.year_event_id,
        "character": {
            "name": state.character.name,
            "spiritual_root": state.character.spiritual_root,
            "age": state.character.age,
            "perk_id": state.character.perk_id,
            "art_id": state.character.art_id,
            "qi": state.character.qi,
            "health": state.character.health,
            "body": state.character.body,
            "sense": state.character.sense,
            "alchemy": state.character.alchemy,
            "lifespan": state.character.lifespan,
            "log": list(state.character.log),
            "seen_event_ids": list(state.character.seen_event_ids),
        },
    }
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def load_game(path: Path = SAVE_PATH) -> GameState | None:
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    character_data = data["character"]
    character = Character(
        name=character_data["name"],
        spiritual_root=character_data["spiritual_root"],
        age=character_data["age"],
        perk_id=character_data["perk_id"],
        art_id=character_data["art_id"],
        qi=character_data["qi"],
        health=character_data["health"],
        body=character_data["body"],
        sense=character_data["sense"],
        alchemy=character_data["alchemy"],
        lifespan=character_data["lifespan"],
        log=list(character_data.get("log", [])),
        seen_event_ids=list(character_data.get("seen_event_ids", [])),
    )
    state = GameState(
        version=data.get("version", 1),
        phase=data["phase"],
        character=character,
        perk_offer=list(data.get("perk_offer", [])),
        art_offer=list(data.get("art_offer", [])),
        year_event_id=data.get("year_event_id"),
    )
    _validate(state)
    return state


def _validate(state: GameState) -> None:
    character = state.character
    if character.perk_id is not None and character.perk_id not in PERKS:
        raise ValueError(f"Unknown perk: {character.perk_id}")
    if character.art_id is not None and character.art_id not in ARTS:
        raise ValueError(f"Unknown art: {character.art_id}")
    if state.phase not in {"perk_draft", "art_draft", "play"}:
        raise ValueError(f"Unknown phase: {state.phase}")
    if state.phase in {"art_draft", "play"} and character.perk_id is None:
        raise ValueError("A life past birth needs a perk.")
    if state.year_event_id is not None and state.year_event_id not in EVENT_BY_ID:
        raise ValueError(f"Unknown event: {state.year_event_id}")
    unknown = [event_id for event_id in character.seen_event_ids if event_id not in EVENT_BY_ID]
    if unknown:
        raise ValueError(f"Unknown event: {unknown[0]}")
