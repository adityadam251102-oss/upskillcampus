import json
import tempfile
import unittest
from pathlib import Path

from quiz_game import calculate_score, load_questions


class QuizGameTests(unittest.TestCase):
    def test_loads_supplied_question_file(self):
        path = Path(__file__).resolve().with_name("questions.json")
        questions = load_questions(path)
        self.assertGreaterEqual(len(questions), 1)
        self.assertIn(questions[0]["answer"], questions[0]["options"])

    def test_validates_answer_key(self):
        for answer in ("Z", ["A"]):
            with self.subTest(answer=answer), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "bad.json"
                path.write_text(json.dumps([{"question": "Q?", "options": {"A": "a", "B": "b"}, "answer": answer}]))
                with self.assertRaises(ValueError):
                    load_questions(path)

    def test_calculates_score(self):
        questions = [
            {"question": "Q1", "options": {"A": "a", "B": "b"}, "answer": "A"},
            {"question": "Q2", "options": {"A": "a", "B": "b"}, "answer": "B"},
        ]
        self.assertEqual(calculate_score(questions, ["a", "B"]), 2)


if __name__ == "__main__":
    unittest.main()
