"""A small, dependency-free terminal assistant."""

from __future__ import annotations

import ast
import operator
import random
from datetime import datetime


NAME = "Jarvis"
JOKES = (
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "I told my computer I needed a break, so it went to sleep.",
    "Why did the developer go broke? Because they used up all their cache.",
)

SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def calculate(expression: str) -> str:
    """Evaluate a small, safe subset of Python arithmetic expressions."""

    def evaluate(node: ast.AST) -> int | float:
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in SAFE_OPERATORS:
            return SAFE_OPERATORS[type(node.op)](
                evaluate(node.left), evaluate(node.right)
            )
        if isinstance(node, ast.UnaryOp) and type(node.op) in SAFE_OPERATORS:
            return SAFE_OPERATORS[type(node.op)](evaluate(node.operand))
        raise ValueError("Only numbers and basic arithmetic operators are allowed.")

    try:
        tree = ast.parse(expression, mode="eval")
        return str(evaluate(tree.body))
    except (SyntaxError, ValueError, ZeroDivisionError, OverflowError) as error:
        return f"Calculation failed: {error}"


def respond(message: str) -> str | None:
    text = message.strip().lower()

    if not text:
        return "I'm listening."
    if text in {"exit", "quit", "bye", "goodbye"}:
        return None
    if text in {"hi", "hello", "hey", "jarvis"}:
        return f"Hello! I'm {NAME}. Type 'help' to see what I can do."
    if text in {"help", "commands", "what can you do"}:
        return (
            "I can tell you the time or date, calculate basic expressions, "
            "tell a joke, echo text, or say goodbye."
        )
    if text in {"time", "what time is it"}:
        return datetime.now().strftime("The time is %H:%M:%S.")
    if text in {"date", "what date is it", "what is today's date"}:
        return datetime.now().strftime("Today's date is %A, %d %B %Y.")
    if text.startswith("calculate ") or text.startswith("calc "):
        expression = message.strip().split(maxsplit=1)[1]
        return calculate(expression)
    if text in {"joke", "tell me a joke"}:
        return random.choice(JOKES)
    if text.startswith("echo "):
        return message.strip()[5:]
    return "I'm a basic bot, so I don't understand that yet. Try 'help'."


def main() -> None:
    print(f"{NAME} is online. Type 'help' or 'exit'.")
    while True:
        try:
            message = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break

        reply = respond(message)
        if reply is None:
            print(f"{NAME}: Goodbye.")
            break
        print(f"{NAME}: {reply}")


if __name__ == "__main__":
    main()
