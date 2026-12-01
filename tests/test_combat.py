import unittest

from wuxia_life.combat import (
    BASE_WEIGHTS,
    CombatWeights,
    acts_before,
    add_weights,
    combat_profile,
    combined_weights,
)
from wuxia_life.model import Character


def _fighter(**kwargs) -> Character:
    defaults = dict(
        name="Qiu",
        spiritual_root="Earth",
        perk_id="fate_thread",
        qi=10,
        health=8,
        body=10,
        sense=4,
    )
    defaults.update(kwargs)
    return Character(**defaults)


class CombatTests(unittest.TestCase):
    def test_base_ratios_match_the_mortal_formula(self):
        character = _fighter(perk_id=None, art_id=None)
        profile = combat_profile(character)
        self.assertEqual(profile.max_hp, 8 * 1.0 + 10 * 0.2)
        self.assertEqual(profile.physical_attack, 10 * 0.3 + 10 * 1.0)
        self.assertEqual(profile.spiritual_attack, 10 * 1.0 + 10 * 0.3)
        self.assertEqual(profile.dodge, 4 * 1.0)
        self.assertEqual(profile.physical_block, 10 * 1.0)
        self.assertEqual(profile.spiritual_block, 10 * 1.0)
        self.assertEqual(profile.initiative, 4 * 1.0)

    def test_health_outweighs_body_in_max_hp(self):
        healthy = combat_profile(_fighter(perk_id=None, health=10, body=0))
        sturdy = combat_profile(_fighter(perk_id=None, health=0, body=10))
        self.assertGreater(healthy.max_hp, sturdy.max_hp)

    def test_bone_forging_and_a_body_art_raise_the_body_ratios(self):
        weights = combined_weights(_fighter(perk_id="bone_forging", art_id="earth_bone"))
        self.assertEqual(weights.phys_atk_body, BASE_WEIGHTS.phys_atk_body + 0.3 + 0.35)
        self.assertEqual(weights.phys_block_body, BASE_WEIGHTS.phys_block_body + 0.4 + 0.35)
        self.assertEqual(weights.hp_body, BASE_WEIGHTS.hp_body + 0.2 + 0.15)

    def test_crimson_sun_raises_spiritual_attack_from_qi(self):
        plain = combat_profile(_fighter(perk_id=None, art_id=None))
        burning = combat_profile(_fighter(perk_id=None, art_id="crimson_sun"))
        self.assertGreater(burning.spiritual_attack, plain.spiritual_attack)
        self.assertGreater(burning.spiritual_block, plain.spiritual_block)

    def test_void_step_raises_dodge_and_initiative(self):
        plain = combat_profile(_fighter(perk_id=None, art_id=None))
        stepping = combat_profile(_fighter(perk_id=None, art_id="void_step"))
        self.assertGreater(stepping.dodge, plain.dodge)
        self.assertGreater(stepping.initiative, plain.initiative)
        self.assertLess(stepping.physical_attack, plain.physical_attack)

    def test_a_penalty_cannot_push_a_ratio_below_zero(self):
        sunk = add_weights(BASE_WEIGHTS, CombatWeights(dodge_sense=-5))
        self.assertEqual(sunk.dodge_sense, 0.0)

    def test_max_hp_never_falls_below_one(self):
        profile = combat_profile(_fighter(perk_id=None, health=0, body=0))
        self.assertEqual(profile.max_hp, 1.0)

    def test_higher_initiative_acts_first(self):
        quick = combat_profile(_fighter(perk_id="clear_mind", sense=6))
        slow = combat_profile(_fighter(perk_id=None, sense=6))
        self.assertTrue(acts_before(quick, slow))
        self.assertFalse(acts_before(slow, quick))


if __name__ == "__main__":
    unittest.main()
