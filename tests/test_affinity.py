import unittest

from wuxia_life.effects import apply_gains
from wuxia_life.events import events_for, visible_choices, EVENT_BY_ID
from wuxia_life.factions import affinity_label, faces_hostility
from wuxia_life.model import Character, Gains


def _life(**kwargs) -> Character:
    defaults = dict(name="Qiu", spiritual_root="Earth", age=30, perk_id="clear_mind")
    defaults.update(kwargs)
    return Character(**defaults)


def _ids(character: Character) -> set[str]:
    return {event.id for event in events_for(character)}


class AffinityTests(unittest.TestCase):
    def test_affinity_stays_between_minus_100_and_100(self):
        saint = _life(affinity=95)
        villain = _life(affinity=-95)
        apply_gains(saint, Gains(affinity=20))
        apply_gains(villain, Gains(affinity=-20))
        self.assertEqual(saint.affinity, 100)
        self.assertEqual(villain.affinity, -100)

    def test_labels_follow_the_extremes(self):
        self.assertEqual(affinity_label(0), "Neutral")
        self.assertEqual(affinity_label(60), "Righteous")
        self.assertEqual(affinity_label(-60), "Villainous")
        self.assertEqual(affinity_label(20), "Kind")
        self.assertEqual(affinity_label(-20), "Cruel")

    def test_a_neutral_civilian_gets_open_adult_events_only(self):
        found = _ids(_life())
        self.assertIn("beggar_gate", found)
        self.assertIn("tax_year", found)
        self.assertNotIn("garrison_tribunal", found)
        self.assertNotIn("sect_contribution", found)
        self.assertNotIn("own_people_evil", found)
        self.assertNotIn("righteous_hunt", found)
        self.assertNotIn("shrine_restoration", found)

    def test_faction_events_require_that_faction(self):
        soldier = _ids(_life(faction_id="military", affinity=-80))
        self.assertIn("night_patrol", soldier)
        self.assertIn("own_people_evil", soldier)
        self.assertNotIn("honest_margin", soldier)

    def test_extreme_evil_draws_outside_hostility(self):
        civilian = _life(affinity=-80)
        self.assertTrue(faces_hostility(civilian, "low", "other"))
        self.assertFalse(faces_hostility(civilian, "low", "own"))
        self.assertIn("righteous_hunt", _ids(civilian))
        self.assertNotIn("own_people_evil", _ids(civilian))

    def test_a_righteous_sect_turns_on_extreme_evil(self):
        disciple = _life(faction_id="sect", subfaction_id="azure_cloud", affinity=-70)
        self.assertTrue(faces_hostility(disciple, "low", "own"))
        self.assertIn("own_people_evil", _ids(disciple))

    def test_salt_cart_and_the_furnace_reject_extreme_good(self):
        smuggler = _life(faction_id="merchant", subfaction_id="salt_cart", affinity=80)
        self.assertTrue(faces_hostility(smuggler, "high", "own"))
        self.assertIn("own_people_good", _ids(smuggler))
        self.assertIn("salt_road", _ids(smuggler))
        saint = _life(affinity=80)
        self.assertNotIn("own_people_good", _ids(saint))
        self.assertIn("salt_road", _ids(saint))

    def test_kind_and_cruel_choices_stay_hidden_at_neutral(self):
        labels = [choice.label for choice in visible_choices(EVENT_BY_ID["beggar_gate"], _life())]
        self.assertNotIn("Find him a day's work instead of a coin.", labels)
        kind = _life(affinity=20)
        kind_labels = [choice.label for choice in visible_choices(EVENT_BY_ID["beggar_gate"], kind)]
        self.assertIn("Find him a day's work instead of a coin.", kind_labels)


if __name__ == "__main__":
    unittest.main()
