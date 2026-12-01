import random
import unittest

from wuxia_life.game import _year_event
from wuxia_life.model import Character, GameState
from wuxia_life.events import (
    EVENT_BY_ID,
    EVENT_LIST,
    YOUTH_AGE_MAX,
    YOUTH_AGE_MIN,
    events_for,
    pick_year_event,
    visible_choices,
)


def _life(age: int, perk: str = "bone_forging", art: str | None = None) -> Character:
    return Character(name="Qiu", spiritual_root="Earth", age=age, perk_id=perk, art_id=art)


class EventTests(unittest.TestCase):
    def test_ids_are_unique(self):
        ids = [event.id for event in EVENT_LIST]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_youth_year_has_an_event(self):
        for age in range(YOUTH_AGE_MIN, YOUTH_AGE_MAX + 1):
            with_art = _life(age, art="earth_bone")
            without_art = _life(age, art=None)
            self.assertTrue(events_for(with_art), age)
            if age == 10:
                self.assertTrue(events_for(without_art), age)
            else:
                self.assertTrue(events_for(with_art) or events_for(without_art))

    def test_crib_is_only_for_infants(self):
        self.assertIn(EVENT_BY_ID["crib"], events_for(_life(1)))
        self.assertNotIn(EVENT_BY_ID["crib"], events_for(_life(8, art="earth_bone")))

    def test_opening_cycle_is_age_ten_and_needs_an_art(self):
        cycle = EVENT_BY_ID["opening_cycle"]
        with_art = _life(10, art="crimson_sun")
        self.assertIn(cycle, events_for(with_art))
        self.assertNotIn(cycle, events_for(_life(10)))
        self.assertNotIn(cycle, events_for(_life(9, art="crimson_sun")))
        for _ in range(5):
            self.assertEqual(pick_year_event(with_art).id, "opening_cycle")

    def test_perk_choices_appear_only_for_that_perk(self):
        crib = EVENT_BY_ID["crib"]
        forging = visible_choices(crib, _life(1, perk="bone_forging"))
        scholar = visible_choices(crib, _life(1, perk="clear_mind"))
        self.assertTrue(any(choice.perk_id == "bone_forging" for choice in forging))
        self.assertTrue(all(choice.perk_id != "bone_forging" for choice in scholar))
        self.assertGreater(len(forging), len(scholar))

    def test_a_seen_event_waits_until_the_others_have_happened(self):
        character = _life(1)
        character.seen_event_ids.append("crib")
        rng = random.Random(0)
        for _ in range(10):
            self.assertNotEqual(pick_year_event(character, rng).id, "crib")

    def test_quitting_during_a_choice_keeps_that_event(self):
        state = GameState(
            phase="play",
            character=_life(4, perk="cauldron_sense"),
            year_event_id="herbalist",
        )
        self.assertEqual(_year_event(state).id, "herbalist")
        labels = [choice.perk_id for choice in visible_choices(_year_event(state), state.character)]
        self.assertIn("cauldron_sense", labels)

    def test_birth_and_later_life_stay_quiet(self):
        self.assertIsNone(pick_year_event(_life(0)))
        self.assertIsNone(pick_year_event(_life(81, art="earth_bone")))


if __name__ == "__main__":
    unittest.main()
