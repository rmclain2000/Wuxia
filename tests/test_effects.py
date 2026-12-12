import unittest
from dataclasses import replace

from wuxia_life.content import ARTS, BASE_LIFESPAN, PERKS
from wuxia_life.effects import apply_gains, choice_gains, yearly_gains
from wuxia_life.events import EVENT_BY_ID
from wuxia_life.model import Character, Gains


def _child(root="Fire", perk="bone_forging", art=None) -> Character:
    return Character(
        name="Qiu",
        spiritual_root=root,
        perk_id=perk,
        art_id=art,
        lifespan=BASE_LIFESPAN + PERKS[perk].lifespan,
    )


class YearlyGainsTests(unittest.TestCase):
    def test_bone_forging_without_an_art_does_not_double_its_own_body(self):
        gains = yearly_gains(_child())
        self.assertEqual(gains.body, 2)
        self.assertEqual(gains.health, 1)
        self.assertEqual(gains.qi, 1)

    def test_bone_forging_doubles_a_body_art(self):
        gains = yearly_gains(_child(root="Fire", art="earth_bone"))
        self.assertEqual(gains.body, 2 + ARTS["earth_bone"].body * 2)
        self.assertEqual(gains.health, 1 + 2)
        self.assertEqual(gains.qi, 1 + 1)

    def test_matching_root_adds_one_qi(self):
        gains = yearly_gains(_child(root="Fire", perk="spirit_well", art="crimson_sun"))
        self.assertEqual(gains.qi, 1 + 3 + 4 + 1)
        self.assertEqual(gains.health, -1)
        self.assertEqual(gains.sense, 1 + 2)

    def test_unmatched_root_has_no_bonus(self):
        gains = yearly_gains(_child(root="Water", perk="spirit_well", art="crimson_sun"))
        self.assertEqual(gains.qi, 1 + 3 + 4)

    def test_mixed_root_matches_every_art(self):
        gains = yearly_gains(_child(root="Mixed", perk="spirit_well", art="white_tiger"))
        self.assertEqual(gains.qi, 1 + 3 + 1 + 1)

    def test_opening_cycle_follows_the_arts_strongest_stat(self):
        follow = EVENT_BY_ID["opening_cycle"].choices[1]
        body_art = choice_gains(_child(art="earth_bone"), follow)
        self.assertEqual(body_art, Gains(body=2))
        fire_art = choice_gains(_child(art="crimson_sun"), follow)
        self.assertEqual(fire_art, Gains(qi=2))

    def test_a_learned_trait_adds_one_to_its_stat(self):
        character = _child(art="crimson_sun")
        character.traits.append("still_breath")
        follow = EVENT_BY_ID["opening_cycle"].choices[1]
        self.assertEqual(choice_gains(character, follow).qi, 3)

    def test_health_cannot_fall_below_one(self):
        character = replace(_child(), health=1)
        apply_gains(character, Gains(health=-4, qi=-10))
        self.assertEqual(character.health, 1)
        self.assertEqual(character.qi, 0)


if __name__ == "__main__":
    unittest.main()
