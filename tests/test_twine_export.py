"""The prologue still covers every stage once it is written out as a story."""

import unittest

from tools.export_twine import story_text


class TwineExportTests(unittest.TestCase):
    def test_the_story_includes_the_sidebar_and_the_last_morning(self):
        text = story_text()
        self.assertIn(":: StoryCaption", text)
        self.assertIn(":: farewell", text)
        self.assertIn(":: FactionGate", text)
        self.assertIn("Keen Ear", text)
        self.assertIn("setup.showTraits", text)
        self.assertIn(".summary>>", text)
