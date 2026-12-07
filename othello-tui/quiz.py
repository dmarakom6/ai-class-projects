#!/usr/bin/env python3
"""A temporary terminal quiz over the Othello minimax source in src/othello_tui.

Run from this directory:

    python3 quiz.py
    python3 quiz.py --count 10 --seed 7
    python3 quiz.py --kind fill
    python3 quiz.py --check

No third-party dependencies. Answers are submitted as 1-4 (or a-d); s skips,
q quits.
"""

from __future__ import annotations

import argparse
import os
import random
import shutil
import sys
import textwrap
from dataclasses import dataclass

from quiz_bank import KIND_LABELS, KIND_STYLES, QUESTIONS, Question


class QuitQuiz(Exception):
    """Raised when the user presses q or stdin ends."""


class Style:
    """Small ANSI helper that becomes a no-op when colour is disabled."""

    _CODES = {
        "bold": "1",
        "dim": "2",
        "red": "31",
        "green": "32",
        "yellow": "33",
        "blue": "34",
        "magenta": "35",
        "cyan": "36",
        "white": "37",
    }

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def __call__(self, text: str, *styles: str) -> str:
        if not self.enabled or not styles:
            return text
        codes = ";".join(self._CODES[style] for style in styles)
        return f"\033[{codes}m{text}\033[0m"


@dataclass(frozen=True)
class PreparedQuestion:
    question: Question
    options: tuple[str, ...]
    correct: int


@dataclass(frozen=True)
class Result:
    prepared: PreparedQuestion
    chosen: int | None

    @property
    def is_correct(self) -> bool:
        return self.chosen is not None and self.chosen == self.prepared.correct


def prepare(question: Question, rng: random.Random) -> PreparedQuestion:
    """Shuffle the four options while remembering where the answer landed."""
    options = list(question.options)
    rng.shuffle(options)
    return PreparedQuestion(
        question=question,
        options=tuple(options),
        correct=options.index(question.options[question.correct]),
    )


def terminal_width() -> int:
    columns = shutil.get_terminal_size((90, 24)).columns
    return max(60, min(columns - 2, 96))


def fill(text: str, width: int, indent: str = "") -> str:
    return textwrap.fill(
        text,
        width=width,
        initial_indent=indent,
        subsequent_indent=indent,
        replace_whitespace=False,
    )


def show_intro(ui: Style, width: int, total: int) -> None:
    print()
    print(ui("OTHELLO CODE QUIZ", "bold", "cyan"))
    print(ui("the minimax files  ·  fill in  ·  explain  ·  trace", "dim"))
    print(ui("─" * (width - 2), "dim"))
    noun = "question" if total == 1 else "questions"
    print(
        fill(
            f"{total} {noun}. Answer with 1-4 or a-d; s skips, q quits.",
            width,
            indent="  ",
        )
    )


def wrap_code_line(line: str, limit: int) -> list[str]:
    """Wrap a long code line at a space, indenting the continuation."""
    if len(line) <= limit:
        return [line]

    indent = len(line) - len(line.lstrip(" "))
    continuation = " " * min(indent + 4, max(0, limit // 2))
    chunks: list[str] = []
    current = line
    while len(current) > limit:
        split = current.rfind(" ", 0, limit)
        if split <= indent:
            split = limit
        chunks.append(current[:split].rstrip())
        current = continuation + current[split:].lstrip()
    chunks.append(current)
    return chunks


def show_code(code: str, source: str, width: int, ui: Style) -> None:
    code = textwrap.dedent(code).strip("\n")
    limit = max(20, width - 8)
    lines = [
        wrapped
        for line in code.splitlines()
        for wrapped in wrap_code_line(line, limit)
    ]
    inner = max((len(line) for line in lines), default=20)
    inner = max(inner, 20)

    label = f" {source} "
    top = "  ┌" + label + "─" * max(1, inner + 2 - len(label)) + "┐"
    print(ui(top, "dim"))
    for line in lines:
        print(ui("  │ ", "dim") + line.ljust(inner) + ui(" │", "dim"))
    print(ui("  └" + "─" * (inner + 2) + "┘", "dim"))


def show_question(
    prepared: PreparedQuestion,
    number: int,
    total: int,
    score: int,
    ui: Style,
    width: int,
) -> None:
    question = prepared.question
    bar_width = 16
    filled = round(bar_width * (number - 1) / total)
    bar = "█" * filled + "░" * (bar_width - filled)

    print()
    print(
        f"  {ui(f'Question {number}/{total}', 'bold')}  "
        f"{ui(bar, 'cyan')}  {ui(f'{score} correct', 'dim')}"
    )
    print(
        f"  {ui(KIND_LABELS[question.kind], KIND_STYLES[question.kind], 'bold')}"
        f"  {ui('· ' + question.source, 'dim')}"
    )
    print()
    print(fill(question.prompt, width, indent="  "))

    if question.code:
        print()
        show_code(question.code, question.source, width, ui)

    print()
    for index, option in enumerate(prepared.options, 1):
        print(
            textwrap.fill(
                option,
                width=width,
                initial_indent=f"  {index}. ",
                subsequent_indent="     ",
                replace_whitespace=False,
            )
        )


def ask_answer(count: int, ui: Style) -> int | None:
    """Return a zero-based option index, None for skip, or raise QuitQuiz."""
    while True:
        try:
            raw = input(f"  {ui('answer', 'bold')} [1-{count}, s, q] > ")
        except (EOFError, KeyboardInterrupt):
            print()
            raise QuitQuiz from None

        value = raw.strip().lower()
        if value in {"q", "quit", "exit"}:
            raise QuitQuiz
        if value in {"s", "skip"}:
            return None
        if value.isdigit():
            number = int(value)
            if 1 <= number <= count:
                return number - 1
        if len(value) == 1 and value in "abcd"[:count]:
            return ord(value) - ord("a")

        print(ui(f"  Please type 1-{count}, a-{'abcd'[count - 1]}, s, or q.", "yellow"))


def show_feedback(
    prepared: PreparedQuestion, chosen: int | None, ui: Style, width: int
) -> None:
    question = prepared.question
    answer = prepared.options[prepared.correct]

    if chosen is None:
        print(f"  {ui('Skipped.', 'yellow', 'bold')}")
        print(fill(f"Answer: {answer}", width, indent="    "))
    elif chosen == prepared.correct:
        print(f"  {ui('Correct.', 'green', 'bold')}")
    else:
        print(f"  {ui('Not quite.', 'red', 'bold')}")
        print(fill(f"Your answer: {prepared.options[chosen]}", width, indent="    "))
        print(fill(f"Correct answer: {answer}", width, indent="    "))

    print()
    print(fill(question.explanation, width, indent="  "))


def verdict(percent: int) -> str:
    if percent == 100:
        return "Flawless. The minimax has no secrets left for you."
    if percent >= 90:
        return "Excellent. You know both the rules and the search."
    if percent >= 75:
        return "Solid. Re-read the misses and the pass contract will stick."
    if percent >= 50:
        return "A good start — the pruning logic is worth another pass."
    return "Worth another run: the details of alpha-beta are doing the damage."


def run_round(
    prepared_questions: list[PreparedQuestion], ui: Style, width: int
) -> tuple[list[Result], bool]:
    """Play one round. Returns the results and whether it ended early."""
    results: list[Result] = []
    score = 0

    for number, prepared in enumerate(prepared_questions, 1):
        show_question(prepared, number, len(prepared_questions), score, ui, width)

        try:
            chosen = ask_answer(len(prepared.options), ui)
        except QuitQuiz:
            return results, True

        if chosen is not None and chosen == prepared.correct:
            score += 1
        show_feedback(prepared, chosen, ui, width)
        results.append(Result(prepared, chosen))

        try:
            input(ui("  Press Enter to continue... ", "dim"))
        except (EOFError, KeyboardInterrupt):
            return results, len(results) < len(prepared_questions)

    return results, False


def show_summary(
    results: list[Result],
    planned: int,
    ui: Style,
    width: int,
    early: bool,
) -> None:
    attempted = len(results)
    correct = sum(1 for result in results if result.is_correct)
    skipped = sum(1 for result in results if result.chosen is None)

    print()
    print(ui("─" * (width - 2), "dim"))
    print(f"  {ui('RESULTS', 'bold')}" + ("  (stopped early)" if early else ""))

    if attempted == 0:
        print("  No questions answered.")
        return

    percent = round(100 * correct / attempted)
    print(f"  Score: {ui(str(correct), 'bold')} / {attempted}  ({percent}%)")
    if skipped:
        print(f"  Skipped: {skipped}")
    if early and attempted < planned:
        print(f"  Questions shown: {attempted} of {planned}")

    bar_width = 24
    filled = round(bar_width * correct / attempted)
    colour = "green" if percent >= 75 else "yellow" if percent >= 50 else "red"
    print(f"  {ui('█' * filled + '░' * (bar_width - filled), colour)}")
    print(fill(verdict(percent), width, indent="  "))

    missed = [result for result in results if not result.is_correct]
    if missed:
        print()
        print(f"  {ui('Review', 'bold')}")
        for result in missed:
            question = result.prepared.question
            print()
            print(f"  {ui(question.qid, 'dim')}  {ui(question.source, 'dim')}")
            print(fill(question.prompt, width, indent="    "))
            answer = result.prepared.options[result.prepared.correct]
            print(fill(f"Correct: {answer}", width, indent="    "))


def ask_yes_no(question: str, ui: Style) -> bool:
    while True:
        try:
            raw = input(f"  {question} [y/N] ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return False
        if raw in {"", "n", "no"}:
            return False
        if raw in {"y", "yes"}:
            return True
        print(ui("  Please answer y or n.", "yellow"))


def validate_bank() -> None:
    errors: list[str] = []
    seen: set[str] = set()

    for question in QUESTIONS:
        if question.qid in seen:
            errors.append(f"{question.qid}: duplicate qid")
        seen.add(question.qid)
        if question.kind not in KIND_LABELS:
            errors.append(f"{question.qid}: unknown kind {question.kind!r}")
        if not question.source.endswith(".py"):
            errors.append(f"{question.qid}: source should be a .py file")
        if len(question.options) != 4:
            errors.append(f"{question.qid}: expected 4 options")
        if len(set(question.options)) != len(question.options):
            errors.append(f"{question.qid}: duplicate options")
        if not 0 <= question.correct < len(question.options):
            errors.append(f"{question.qid}: correct index out of range")
        if not question.prompt.strip():
            errors.append(f"{question.qid}: empty prompt")
        if not question.explanation.strip():
            errors.append(f"{question.qid}: empty explanation")
        if not question.code.strip():
            errors.append(f"{question.qid}: empty code snippet")

    if errors:
        raise SystemExit("Question bank is invalid:\n  " + "\n  ".join(errors))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Terminal multiple-choice quiz over the Othello minimax code."
    )
    parser.add_argument(
        "--count",
        type=int,
        default=None,
        help="number of questions to ask (default: all in the selected pool)",
    )
    parser.add_argument("--seed", type=int, default=None, help="seed for reproducibility")
    parser.add_argument(
        "--kind",
        choices=("all", "fill", "why", "trace"),
        default="all",
        help="restrict the quiz to one question type",
    )
    parser.add_argument(
        "--no-shuffle",
        action="store_true",
        help="keep question order (answer choices are still shuffled)",
    )
    parser.add_argument("--no-color", action="store_true", help="disable ANSI colours")
    parser.add_argument(
        "--check", action="store_true", help="validate the question bank and exit"
    )
    parser.add_argument(
        "--list", action="store_true", help="list the question ids and exit"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    validate_bank()

    counts = {kind: sum(q.kind == kind for q in QUESTIONS) for kind in KIND_LABELS}
    if args.check:
        detail = ", ".join(f"{kind} {counts[kind]}" for kind in KIND_LABELS)
        print(f"Question bank OK: {len(QUESTIONS)} questions ({detail}).")
        return 0
    if args.list:
        for question in QUESTIONS:
            print(f"{question.qid:<28} {question.kind:<5} {question.source}")
        return 0

    if args.count is not None and args.count < 1:
        parser.error("--count must be a positive number")

    pool = [q for q in QUESTIONS if args.kind == "all" or q.kind == args.kind]
    if not pool:
        parser.error(f"no questions of kind {args.kind!r}")

    use_colour = (
        not args.no_color
        and sys.stdout.isatty()
        and os.environ.get("NO_COLOR") is None
        and os.environ.get("TERM") != "dumb"
    )
    ui = Style(use_colour)
    width = terminal_width()

    rng = random.Random(args.seed)
    selected = list(pool)
    if not args.no_shuffle:
        rng.shuffle(selected)
    if args.count is not None:
        selected = selected[: args.count]

    prepared = [prepare(question, rng) for question in selected]

    show_intro(ui, width, len(prepared))
    results, early = run_round(prepared, ui, width)
    show_summary(results, len(prepared), ui, width, early)

    if early:
        print()
        print(ui("  Quiz ended early.", "dim"))
        return 0

    missed = [result for result in results if not result.is_correct]
    if missed and ask_yes_no(
        f"Retry {len(missed)} missed question(s)?", ui
    ):
        retry = [prepare(result.prepared.question, rng) for result in missed]
        if not args.no_shuffle:
            rng.shuffle(retry)
        print()
        print(f"  {ui('PRACTICE ROUND', 'bold', 'magenta')}")
        retry_results, retry_early = run_round(retry, ui, width)
        show_summary(retry_results, len(retry), ui, width, retry_early)

    print()
    print(ui("  Done. The minimax is a little less mysterious now.", "dim"))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\n  Interrupted.")
        raise SystemExit(130) from None
