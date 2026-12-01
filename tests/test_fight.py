import random
import unittest

from wuxia_life.attacks import ART_ATTACKS, ATTACK_SETS, Attack, attacks_for
from wuxia_life.combat import CombatProfile
from wuxia_life.content import ART_LIST
from wuxia_life.events import EVENT_LIST, EventChoice
from wuxia_life.fight import (
    ENCOUNTERS,
    PLAYER_SIDE,
    Fighter,
    blow,
    build_encounter,
    choose_best,
    run_fight,
)
from wuxia_life.game import _choice_outcome
from wuxia_life.model import Character, Gains


class _Roll:
    def __init__(self, value: float) -> None:
        self.value = value

    def random(self) -> float:
        return self.value


def _profile(**kwargs) -> CombatProfile:
    values = dict(
        max_hp=20.0,
        physical_attack=10.0,
        spiritual_attack=0.0,
        dodge=0.0,
        physical_block=0.0,
        spiritual_block=0.0,
        initiative=1.0,
    )
    values.update(kwargs)
    return CombatProfile(**values)


def _fighter(name, side, hp, power, initiative, order=0, controlled=False) -> Fighter:
    attack = Attack("hit", "Hit", "hits", physical=1.0)
    return Fighter(
        name=name,
        side=side,
        profile=_profile(max_hp=hp, physical_attack=power, initiative=initiative),
        hp=float(hp),
        attacks=(attack,),
        order=order,
        controlled=controlled,
        style="Test",
    )


def _life(**kwargs) -> Character:
    defaults = dict(
        name="Qiu",
        spiritual_root="Earth",
        age=30,
        perk_id="bone_forging",
        art_id="earth_bone",
        qi=40,
        health=24,
        body=30,
        sense=8,
    )
    defaults.update(kwargs)
    return Character(**defaults)


class FightTests(unittest.TestCase):
    def test_each_art_has_its_own_attacks(self):
        ids = []
        for art in ART_LIST:
            attacks = attacks_for(art.id)
            self.assertGreaterEqual(len(attacks), 3)
            self.assertNotIn("Closed Fist", [attack.name for attack in attacks])
            ids.extend(attack.id for attack in attacks)
        for attacks in ATTACK_SETS.values():
            ids.extend(attack.id for attack in attacks)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreater(ART_ATTACKS["void_step"][0].accuracy, ART_ATTACKS["crimson_sun"][2].accuracy)

    def test_a_landed_blow_is_cut_by_its_own_block(self):
        attack = Attack("hit", "Hit", "hits", physical=1.0, spiritual=1.0)
        attacker = _profile(physical_attack=10, spiritual_attack=10)
        open_guard = _profile()
        walled = _profile(physical_block=10, spiritual_block=10)
        self.assertAlmostEqual(blow(attacker, open_guard, attack)[1], 4.4)
        self.assertAlmostEqual(blow(attacker, walled, attack)[1], 2.2)
        body_wall = _profile(physical_block=10, spiritual_block=0)
        self.assertAlmostEqual(blow(attacker, body_wall, attack)[1], 3.3)

    def test_high_dodge_can_miss(self):
        attacker = _fighter("Qiu", "player", 10, 1, 2, controlled=True)
        defender = _fighter("Bandit", "enemy", 10, 1, 0)
        defender.profile = _profile(dodge=1000, initiative=0)
        lines = []

        def choose_first(_fighter, foes):
            return _fighter.attacks[0], foes[0]

        result = run_fight(
            [attacker, defender],
            rng=_Roll(0.5),
            chooser=choose_first,
            output=lines.append,
        )
        self.assertTrue(any("dodges" in line for line in lines))
        self.assertEqual(defender.hp, 10)
        self.assertIsNotNone(result)

    def test_higher_initiative_can_end_the_fight_before_the_other_side_acts(self):
        hero = _fighter("Qiu", "player", 10, 80, 5)
        bandit = _fighter("Bandit", "enemy", 10, 80, 1)
        lines = []
        result = run_fight([hero, bandit], rng=_Roll(0.0), chooser=choose_best, output=lines.append)
        self.assertTrue(result.player_won)
        self.assertLessEqual(bandit.hp, 0)
        self.assertEqual(hero.hp, 10)
        self.assertFalse(any(line.startswith("Bandit hits") for line in lines))

    def test_one_fallen_ally_does_not_end_the_fight(self):
        hero = _fighter("Qiu", "player", 40, 80, 5, order=0)
        ally = _fighter("Driver", "player", 8, 0, 1, order=1)
        lead = _fighter("Lead", "enemy", 10, 50, 10, order=2)
        rear = _fighter("Rear", "enemy", 10, 0, 0, order=3)
        result = run_fight(
            [hero, ally, lead, rear],
            rng=_Roll(0.0),
            chooser=choose_best,
            output=lambda _line: None,
        )
        self.assertTrue(result.player_won)
        self.assertLessEqual(ally.hp, 0)
        self.assertLessEqual(lead.hp, 0)
        self.assertLessEqual(rear.hp, 0)
        self.assertGreater(hero.hp, 0)

    def test_the_player_side_loses_only_when_everyone_on_it_is_down(self):
        hero = _fighter("Qiu", "player", 5, 0, 0)
        enemy = _fighter("Bandit", "enemy", 20, 80, 5)
        result = run_fight([hero, enemy], rng=_Roll(0.0), chooser=choose_best, output=lambda _line: None)
        self.assertFalse(result.player_won)
        self.assertLessEqual(hero.hp, 0)
        self.assertGreater(enemy.hp, 0)

    def test_quitting_on_your_turn_stops_the_fight(self):
        hero = _fighter("Qiu", "player", 10, 10, 5, controlled=True)
        enemy = _fighter("Bandit", "enemy", 10, 10, 0)
        result = run_fight(
            [hero, enemy],
            rng=_Roll(0.0),
            chooser=lambda _fighter, _foes: None,
            output=lambda _line: None,
        )
        self.assertIsNone(result)
        self.assertEqual(enemy.hp, 10)

    def test_a_lost_fight_drops_the_choice_reward(self):
        choice = EventChoice("Defend the drivers.", body=2, affinity=8, encounter_id="caravan_bandits")
        lost, lost_line = _choice_outcome(_life(), choice, "lost")
        won, won_line = _choice_outcome(_life(), choice, "won")
        self.assertEqual(lost, Gains())
        self.assertIn("defeated", lost_line)
        self.assertEqual(won.body, 2)
        self.assertEqual(won.affinity, 8)
        self.assertIn("wins", won_line)

    def test_every_fight_choice_names_a_real_encounter(self):
        ids = {
            choice.encounter_id
            for event in EVENT_LIST
            for choice in event.choices
            if choice.encounter_id
        }
        self.assertTrue(ids <= set(ENCOUNTERS))
        caravan = ENCOUNTERS["caravan_bandits"]
        self.assertEqual(sum(item.side == PLAYER_SIDE for item in caravan.opponents), 1)
        self.assertEqual(sum(item.side != PLAYER_SIDE for item in caravan.opponents), 2)

    def test_scaled_fights_end_with_one_side_unable_to_continue(self):
        character = _life()
        for encounter_id in ("road_bandits", "sword_rival", "caravan_bandits", "wolf_hunt"):
            for seed in range(8):
                fighters = build_encounter(ENCOUNTERS[encounter_id], character)
                result = run_fight(
                    fighters,
                    rng=random.Random(seed),
                    chooser=choose_best,
                    output=lambda _line: None,
                )
                defeated = [
                    side
                    for side in {fighter.side for fighter in fighters}
                    if all(fighter.hp <= 0 for fighter in fighters if fighter.side == side)
                ]
                self.assertIsNotNone(result)
                self.assertEqual(
                    len(defeated),
                    1,
                    f"{encounter_id} seed {seed} ended without one side down",
                )


if __name__ == "__main__":
    unittest.main()
