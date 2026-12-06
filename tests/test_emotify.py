import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

# Make the project root importable when running `python -m unittest discover -s tests`.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import emotify  # noqa: E402
from lexicon import LEXICON  # noqa: E402


class TestEmotions(unittest.TestCase):
    def test_joy(self):
        result = emotify.analyze("What a wonderful day, I am so happy and excited!")
        self.assertEqual(result["dominant"], ["joy"])
        self.assertEqual(result["scores"]["joy"], 3)

    def test_sadness(self):
        result = emotify.analyze("I feel lonely and heartbroken, I cried all night.")
        self.assertEqual(result["dominant"], ["sadness"])
        self.assertEqual(result["scores"]["sadness"], 3)

    def test_anger(self):
        result = emotify.analyze("This is so unfair. I am furious and really annoyed.")
        self.assertEqual(result["dominant"], ["anger"])
        self.assertEqual(result["scores"]["anger"], 3)

    def test_anxiety(self):
        result = emotify.analyze("I'm nervous about the exam and worried I will panic.")
        self.assertEqual(result["dominant"], ["anxiety"])
        self.assertEqual(result["scores"]["anxiety"], 3)

    def test_neutral_text(self):
        result = emotify.analyze("The meeting was okay, a normal routine update.")
        self.assertEqual(result["dominant"], ["neutral"])
        self.assertEqual(result["scores"]["neutral"], 3)
        for emotion in ("joy", "sadness", "anger", "anxiety"):
            self.assertEqual(result["scores"][emotion], 0)

    def test_empty_text(self):
        result = emotify.analyze("")
        self.assertEqual(result["dominant"], ["neutral"])
        self.assertEqual(sum(result["scores"].values()), 0)
        self.assertEqual(result["words"], 0)
        self.assertEqual(result["matches"], [])

    def test_no_known_words_is_neutral(self):
        result = emotify.analyze("The train leaves at 7:45 from platform 3.")
        self.assertEqual(result["dominant"], ["neutral"])


class TestDetails(unittest.TestCase):
    def test_tie_reports_both(self):
        result = emotify.analyze("I am happy but worried")
        self.assertEqual(result["dominant"], ["joy", "anxiety"])

    def test_negation_is_ignored(self):
        result = emotify.analyze("I am not happy at all.")
        self.assertEqual(result["scores"]["joy"], 0)
        self.assertEqual(result["negated"], [("happy", "joy")])

    def test_negation_contraction_and_window(self):
        result = emotify.analyze("I don't feel very sad")
        self.assertEqual(result["scores"]["sadness"], 0)

    def test_negation_stops_at_punctuation(self):
        result = emotify.analyze("Not bad. I am happy.")
        self.assertEqual(result["scores"]["joy"], 1)

    def test_simple_inflections(self):
        result = emotify.analyze("She loves it, enjoying every minute, madly")
        self.assertEqual(result["scores"]["joy"], 2)
        self.assertEqual(result["scores"]["anger"], 1)

    def test_case_and_curly_apostrophe(self):
        result = emotify.analyze("I’m SCARED and I can’t be HAPPY")
        self.assertEqual(result["scores"]["anxiety"], 1)
        self.assertEqual(result["scores"]["joy"], 0)

    def test_shares_sum_to_one(self):
        result = emotify.analyze("happy happy sad angry")
        self.assertAlmostEqual(sum(result["shares"].values()), 1.0)
        self.assertAlmostEqual(result["shares"]["joy"], 0.5)


class TestLexicon(unittest.TestCase):
    def test_at_least_40_words_each(self):
        for emotion, words in LEXICON.items():
            self.assertGreaterEqual(len(words), 40, emotion)

    def test_no_word_in_two_emotions(self):
        seen = {}
        for emotion, words in LEXICON.items():
            for word in words:
                self.assertNotIn(word, seen, f"{word!r} in {seen.get(word)} and {emotion}")
                seen[word] = emotion

    def test_words_are_lowercase_single_tokens(self):
        for words in LEXICON.values():
            for word in words:
                self.assertRegex(word, r"^[a-z]+$")


class TestCli(unittest.TestCase):
    def run_cli(self, argv):
        out = io.StringIO()
        with redirect_stdout(out):
            code = emotify.main(argv)
        return code, out.getvalue()

    def test_cli_text(self):
        code, out = self.run_cli(["I", "am", "so", "happy"])
        self.assertEqual(code, 0)
        self.assertIn("Dominant emotion: joy", out)

    def test_cli_file_and_json(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False,
                                         encoding="utf-8") as fh:
            fh.write("I hate waiting. This is ridiculous.")
            path = fh.name
        try:
            code, out = self.run_cli(["--file", path, "--json"])
        finally:
            os.remove(path)
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["dominant"], ["anger"])
        self.assertEqual(data["scores"]["anger"], 2)


if __name__ == "__main__":
    unittest.main()
