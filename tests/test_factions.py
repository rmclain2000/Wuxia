import json
import tempfile
import unittest
from pathlib import Path

from wuxia_life.events import EVENT_BY_ID, visible_choices
from wuxia_life.factions import INVITATIONS, assign_faction, format_faction
from wuxia_life.model import Character, GameState
from wuxia_life.save import load_game, save_game


def _life(**kwargs) -> Character:
    defaults = dict(name="Qiu", spiritual_root="Earth", perk_id="clear_mind")
    defaults.update(kwargs)
    return Character(**defaults)


def _labels(event_id: str, character: Character) -> list[str]:
    return [choice.label for choice in visible_choices(EVENT_BY_ID[event_id], character)]


class FactionTests(unittest.TestCase):
    def test_faction_roads_open_on_a_stat_bar(self):
        bars = {item.faction_id: item for item in INVITATIONS}
        self.assertTrue(bars["civilian"].available(_life(qi=0, sense=0, body=0)))
        self.assertFalse(bars["sect"].available(_life(qi=27)))
        self.assertTrue(bars["sect"].available(_life(qi=28)))
        self.assertFalse(bars["military"].available(_life(body=11)))
        self.assertTrue(bars["merchant"].available(_life(sense=12)))

    def test_a_new_life_is_civilian(self):
        self.assertEqual(format_faction(_life()), "Civilian")
        self.assertIsNone(_life().subfaction_id)

    def test_military_clears_a_previous_sect(self):
        character = _life(faction_id="sect", subfaction_id="azure_cloud")
        changed = assign_faction(character, "military", "iron_bell")
        self.assertEqual(character.faction_id, "military")
        self.assertIsNone(character.subfaction_id)
        self.assertEqual(changed, "Military")

    def test_a_house_and_a_sect_are_part_of_the_label(self):
        merchant = _life(faction_id="merchant", subfaction_id="gold_abacus")
        disciple = _life(faction_id="sect", subfaction_id="quiet_pool")
        self.assertEqual(format_faction(merchant), "Merchant, Gold Abacus House")
        self.assertEqual(format_faction(disciple), "Sect, Quiet Pool Sect")

    def test_faction_choices_stay_hidden_until_you_belong(self):
        civilian = _labels("bandits", _life())
        soldier = _labels("bandits", _life(faction_id="military"))
        merchant = _labels("bandits", _life(faction_id="merchant", subfaction_id="silk_relay"))
        self.assertNotIn("Show the garrison token.", civilian)
        self.assertIn("Show the garrison token.", soldier)
        self.assertIn("Pay them from the house purse.", merchant)
        self.assertNotIn("Pay them from the house purse.", soldier)

    def test_a_sect_choice_requires_that_sect(self):
        furnace = _life(faction_id="sect", subfaction_id="crimson_furnace")
        bell = _life(faction_id="sect", subfaction_id="iron_bell")
        self.assertIn("Fire the pot the way the furnace taught you.", _labels("alchemy_shed", furnace))
        self.assertNotIn("Fire the pot the way the furnace taught you.", _labels("alchemy_shed", bell))
        self.assertIn("Answer with the Iron Bell stance.", _labels("mill_duel", bell))

    def test_only_a_joined_life_can_leave_the_roll(self):
        self.assertNotIn("Cross the name out and go home.", _labels("leave_the_roll", _life()))
        soldier = _life(faction_id="military")
        self.assertIn("Cross the name out and go home.", _labels("leave_the_roll", soldier))

    def test_save_round_trip_keeps_the_faction_and_an_unfinished_draft(self):
        state = GameState(
            phase="play",
            character=_life(age=12, faction_id="civilian"),
            year_event_id="ledger",
            pending_join_faction="merchant",
            pending_choice_label="Sign the house book.",
            subfaction_offer=["gold_abacus", "silk_relay", "herb_stall"],
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "life.json"
            save_game(state, path)
            loaded = load_game(path)
        self.assertEqual(loaded.character.faction_id, "civilian")
        self.assertEqual(loaded.pending_join_faction, "merchant")
        self.assertEqual(loaded.subfaction_offer, state.subfaction_offer)

    def test_an_old_save_without_a_faction_is_civilian(self):
        payload = {
            "version": 1,
            "phase": "play",
            "perk_offer": [],
            "art_offer": [],
            "year_event_id": None,
            "character": {
                "name": "Qiu",
                "spiritual_root": "Wood",
                "age": 3,
                "perk_id": "long_pulse",
                "art_id": None,
                "qi": 1,
                "health": 8,
                "body": 0,
                "sense": 0,
                "alchemy": 0,
                "lifespan": 72,
                "log": [],
            },
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "life.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            loaded = load_game(path)
        self.assertEqual(loaded.character.faction_id, "civilian")
        self.assertIsNone(loaded.character.subfaction_id)


if __name__ == "__main__":
    unittest.main()
