import unittest
from pathlib import Path
from check import check, compare, sentences


class CheckerTests(unittest.TestCase):
    def test_labels(self):
        ref = "The rover carries 12 cameras."
        self.assertEqual(compare(ref, ref)[1], "supported")
        self.assertNotEqual(compare("The rover carries 13 cameras.", ref)[1], "supported")
        self.assertNotEqual(compare("The rover does not carry 12 cameras.", ref)[1], "supported")
        self.assertNotEqual(compare("The rover doesn't carry 12 cameras.", ref)[1], "supported")

    def test_matching(self):
        rows = list(check("Cats sleep. Dogs bark.", "Dogs bark. Birds fly."))
        self.assertEqual(rows[0], ("Dogs bark.", "supported", "Dogs bark."))
        self.assertEqual(rows[1][1], "unsupported")

    def test_example_files(self):
        examples = Path(__file__).parent / "examples"
        reference = (examples / "reference_policy_rules.txt").read_text(encoding="utf-8-sig")
        for filename, expected in [
            ("supported_answer_example.txt", "supported"),
            ("unsupported_answer_example.txt", "unsupported"),
            ("partial_answer_example.txt", "partial"),
        ]:
            with self.subTest(filename=filename):
                answer = (examples / filename).read_text(encoding="utf-8-sig")
                rows = list(check(reference, answer))
                self.assertTrue(rows)
                self.assertEqual([row[1] for row in rows], [expected] * len(rows))

    def test_conflicting_number_is_unsupported(self):
        examples = Path(__file__).parent / "examples"
        reference = (examples / "reference_policy_rules.txt").read_text(encoding="utf-8-sig")
        rows = list(check(reference, "You can return unworn items within 60 days of delivery for a full refund."))
        self.assertEqual([row[1] for row in rows], ["unsupported"])

    def test_reversed_negation_is_unsupported(self):
        examples = Path(__file__).parent / "examples"
        reference = (examples / "reference_policy_rules.txt").read_text(encoding="utf-8-sig")
        rows = list(check(reference, "Final-sale clearance items can be returned."))
        self.assertEqual([row[1] for row in rows], ["unsupported"])

    def test_curly_apostrophe_negation(self):
        self.assertEqual(compare("The door isn\u2019t open.", "The door is not open.")[1], "supported")
        self.assertEqual(compare("The door isn\u2019t open.", "The door is open.")[1], "unsupported")

    def test_numbered_reference(self):
        self.assertEqual(sentences("1. First rule.\n2. Second rule."), ["First rule.", "Second rule."])

    def test_empty(self):
        self.assertEqual(list(check("", "Hello.")), [("Hello.", "unsupported", "")])
        self.assertEqual(sentences("One.\nTwo!"), ["One.", "Two!"])


if __name__ == "__main__":
    unittest.main()
