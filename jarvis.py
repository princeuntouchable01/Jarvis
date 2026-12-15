"""A small, dependency-free terminal assistant."""

from __future__ import annotations

import ast
import json
import operator
import random
from datetime import datetime
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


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


def research(topic: str) -> str:
    """Search Wikipedia and return concise source extracts with citations."""
    topic = topic.strip()
    if not topic:
        return "Please provide a topic, for example: research renewable energy."

    params = urlencode(
        {
            "action": "query",
            "generator": "search",
            "gsrsearch": topic,
            "gsrlimit": 3,
            "prop": "extracts|info",
            "exintro": 1,
            "explaintext": 1,
            "inprop": "url",
            "format": "json",
            "formatversion": 2,
        }
    )
    request = Request(
        f"https://en.wikipedia.org/w/api.php?{params}",
        headers={"User-Agent": "JarvisTerminalBot/1.0 (educational research assistant)"},
    )

    try:
        with urlopen(request, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))
    except (URLError, TimeoutError, json.JSONDecodeError, UnicodeDecodeError) as error:
        return f"Research failed: {error}"

    pages = data.get("query", {}).get("pages", [])
    if not pages:
        return f"No Wikipedia sources found for '{topic}'."

    results = [f"Research results for: {topic} (Wikipedia)\n"]
    for index, page in enumerate(pages, start=1):
        title = page.get("title", "Untitled")
        extract = " ".join(page.get("extract", "").split())
        if len(extract) > 500:
            extract = extract[:497].rsplit(" ", 1)[0] + "..."
        if not extract:
            extract = "No summary is available for this page."
        results.append(
            f"{index}. {title}\n"
            f"   {extract}\n"
            f"   Source: {page.get('fullurl', 'https://en.wikipedia.org/')}"
        )
    return "\n".join(results)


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
            "research a topic on Wikipedia, tell a joke, echo text, or say goodbye."
        )
    if text in {"time", "what time is it"}:
        return datetime.now().strftime("The time is %H:%M:%S.")
    if text in {"date", "what date is it", "what is today's date"}:
        return datetime.now().strftime("Today's date is %A, %d %B %Y.")
    if text.startswith("calculate ") or text.startswith("calc "):
        expression = message.strip().split(maxsplit=1)[1]
        return calculate(expression)
    if text == "research":
        return research("")
    if text.startswith("research "):
        return research(message.strip()[len("research "):])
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
