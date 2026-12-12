"""Shared definitions for scenes and their choices."""

from dataclasses import dataclass


@dataclass(frozen=True)
class EventChoice:
    label: str
    after: str = ""
    qi: int = 0
    health: int = 0
    body: int = 0
    sense: int = 0
    alchemy: int = 0
    affinity: int = 0
    bonus: str = ""
    perk_id: str | None = None
    trait_id: str | None = None
    learn: str | None = None
    faction_id: str | None = None
    subfaction_id: str | None = None
    requires_joined: bool = False
    join_faction: str | None = None
    min_affinity: int | None = None
    max_affinity: int | None = None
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
    faction_id: str | None = None
    subfaction_id: str | None = None
    min_affinity: int | None = None
    max_affinity: int | None = None
    hostility: str | None = None
    hostility_scope: str | None = None
    stage: int | None = None
