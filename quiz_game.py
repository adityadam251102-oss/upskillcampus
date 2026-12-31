"""A file-driven multiple-choice quiz game."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Callable, Any

DEFAULT_QUESTIONS = Path(__file__).resolve().with_name("questions.json")


def load_questions(path: str | Path = DEFAULT_QUESTIONS) -> list[dict[str, Any]]:
    try:
        questions = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise FileNotFoundError(f"Question file not found: {path}")
    except json.JSONDecodeError as exc:
        raise ValueError("Question file is not valid JSON.") from exc
    if not isinstance(questions, list) or not questions:
        raise ValueError("Question file must contain a non-empty list.")
    for index, question in enumerate(questions, start=1):
        if not isinstance(question, dict):
            raise ValueError(f"Question {index} must be an object.")
        prompt = question.get("question")
        options = question.get("options")
        answer = question.get("answer")
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError(f"Question {index} is missing its question text.")
        if not isinstance(options, dict) or len(options) < 2:
            raise ValueError(f"Question {index} must have at least two options.")
        if not all(isinstance(k, str) and isinstance(v, str) for k, v in options.items()):
            raise ValueError(f"Question {index} options must map labels to text.")
        if not isinstance(answer, str) or answer not in options:
            raise ValueError(f"Question {index} answer must match one of its option labels.")
    return questions


def calculate_score(questions: list[dict[str, Any]], answers: list[str]) -> int:
    return sum(
        1 for question, answer in zip(questions, answers)
        if answer.strip().upper() == str(question["answer"]).upper()
    )


def run_quiz(
    questions: list[dict[str, Any]],
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
    shuffle: bool = False,
) -> tuple[int, int]:
    quiz_questions = list(questions)
    if shuffle:
        random.SystemRandom().shuffle(quiz_questions)
    answers: list[str] = []
    for number, question in enumerate(quiz_questions, start=1):
        output_fn(f"\nQuestion {number}: {question['question']}")
        for label, text in question["options"].items():
            output_fn(f"  {label}. {text}")
        valid = {str(label).upper() for label in question["options"]}
        while True:
            response = input_fn("Your answer: ").strip().upper()
            if response in valid:
                answers.append(response)
                break
            output_fn(f"Please enter one of: {', '.join(sorted(valid))}")
        if question.get("explanation"):
            output_fn(f"Explanation: {question['explanation']}")
    score = calculate_score(quiz_questions, answers)
    output_fn(f"\nFinal score: {score}/{len(quiz_questions)}")
    percentage = (score / len(quiz_questions)) * 100
    output_fn(f"Result: {percentage:.1f}%")
    return score, len(quiz_questions)


def main() -> None:
    parser = argparse.ArgumentParser(description="Play a multiple-choice quiz from a JSON file.")
    parser.add_argument("--questions", type=Path, default=DEFAULT_QUESTIONS, help="JSON file containing questions.")
    parser.add_argument("--shuffle", action="store_true", help="Shuffle question order.")
    args = parser.parse_args()
    try:
        questions = load_questions(args.questions)
        run_quiz(questions, shuffle=args.shuffle)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
