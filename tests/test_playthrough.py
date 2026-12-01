import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from wuxia_life.content import BASE_LIFESPAN, PERKS
from wuxia_life.save import load_game

ROOT = Path(__file__).resolve().parents[1]

def _childhood_script() -> str:
    lines = ["Qiu", "1", ""]
    for _age in range(1, 8):
        lines.extend(["1", ""])
    lines.append("1")
    lines.extend(["1", ""])
    lines.extend(["1", ""])
    lines.extend(["1", "q"])
    return "\n".join(lines) + "\n"


def _run(save_path: Path, script: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "wuxia_life", "--save", str(save_path)],
        input=script,
        text=True,
        capture_output=True,
        cwd=ROOT,
        check=False,
    )


class PlaythroughTests(unittest.TestCase):
    def test_a_life_keeps_its_perk_and_art(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "life.json"
            completed = _run(path, _childhood_script())
            self.assertEqual(completed.returncode, 0, completed.stdout + "\n" + completed.stderr)
            state = load_game(path)

        character = state.character
        self.assertEqual(character.name, "Qiu")
        self.assertGreaterEqual(character.age, 11)
        self.assertEqual(character.perk_id, state.perk_offer[0])
        self.assertEqual(character.art_id, state.art_offer[0])
        self.assertEqual(character.lifespan, BASE_LIFESPAN + PERKS[character.perk_id].lifespan)
        self.assertGreater(character.qi, 0)
        self.assertGreaterEqual(character.health, 1)
        self.assertTrue(any(line.startswith("Age 8. Art:") for line in character.log))

    def test_quitting_during_the_perk_draft_resumes_the_same_offer(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "life.json"
            drafted = _run(path, "Qiu\nq\n")
            self.assertEqual(drafted.returncode, 0, drafted.stdout + "\n" + drafted.stderr)
            offered = load_game(path)
            self.assertEqual(offered.phase, "perk_draft")
            self.assertEqual(len(offered.perk_offer), 3)

            resumed = _run(path, "1\n1\nq\n")
            self.assertEqual(resumed.returncode, 0, resumed.stdout + "\n" + resumed.stderr)
            state = load_game(path)

        self.assertEqual(state.perk_offer, offered.perk_offer)
        self.assertEqual(state.character.perk_id, offered.perk_offer[0])
        self.assertEqual(state.character.age, 1)
        self.assertIsNone(state.character.art_id)


if __name__ == "__main__":
    unittest.main()
