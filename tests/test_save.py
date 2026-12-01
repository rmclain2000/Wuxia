import tempfile
import unittest
from pathlib import Path

from wuxia_life.model import Character, GameState
from wuxia_life.save import load_game, save_game


class SaveTests(unittest.TestCase):
    def test_round_trip_keeps_the_draft_and_the_log(self):
        state = GameState(
            phase="play",
            perk_offer=["bone_forging", "clear_mind", "long_pulse"],
            art_offer=["earth_bone", "void_step", "verdant_cauldron"],
            character=Character(
                name="Qiu",
                spiritual_root="Earth",
                age=8,
                perk_id="bone_forging",
                art_id="earth_bone",
                qi=4,
                health=11,
                body=8,
                sense=1,
                alchemy=0,
                lifespan=60,
                log=["Birth. Earth root. Perk: Bone Forging Body."],
                seen_event_ids=["crib", "herbalist"],
            ),
            year_event_id="opening_cycle",
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "life.json"
            save_game(state, path)
            loaded = load_game(path)

        self.assertEqual(loaded.phase, "play")
        self.assertEqual(loaded.character.name, "Qiu")
        self.assertEqual(loaded.character.perk_id, "bone_forging")
        self.assertEqual(loaded.character.art_id, "earth_bone")
        self.assertEqual(loaded.character.age, 8)
        self.assertEqual(loaded.character.qi, 4)
        self.assertEqual(loaded.perk_offer, state.perk_offer)
        self.assertEqual(loaded.art_offer, state.art_offer)
        self.assertEqual(loaded.character.log, state.character.log)
        self.assertEqual(loaded.character.seen_event_ids, ["crib", "herbalist"])
        self.assertEqual(loaded.year_event_id, "opening_cycle")


if __name__ == "__main__":
    unittest.main()
