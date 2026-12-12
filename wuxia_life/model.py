"""Saved life: who the cultivator is, and which draft is waiting."""

from dataclasses import dataclass, field


@dataclass
class Character:
    name: str
    spiritual_root: str
    age: int = 0
    perk_id: str | None = None
    art_id: str | None = None
    faction_id: str = "civilian"
    subfaction_id: str | None = None
    qi: int = 0
    health: int = 8
    body: int = 0
    sense: int = 0
    alchemy: int = 0
    affinity: int = 0
    lifespan: int = 60
    log: list[str] = field(default_factory=list)
    seen_event_ids: list[str] = field(default_factory=list)
    traits: list[str] = field(default_factory=list)


@dataclass
class GameState:
    phase: str
    character: Character
    perk_offer: list[str] = field(default_factory=list)
    art_offer: list[str] = field(default_factory=list)
    year_event_id: str | None = None
    pending_join_faction: str | None = None
    pending_choice_label: str | None = None
    subfaction_offer: list[str] = field(default_factory=list)
    stage: int = 1
    version: int = 2


@dataclass(frozen=True)
class Gains:
    qi: int = 0
    health: int = 0
    body: int = 0
    sense: int = 0
    alchemy: int = 0
    affinity: int = 0

    def __iter__(self):
        yield "qi", self.qi
        yield "health", self.health
        yield "body", self.body
        yield "sense", self.sense
        yield "alchemy", self.alchemy
