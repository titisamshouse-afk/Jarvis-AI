from __future__ import annotations

import ast
import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


class SafeMathEvaluator(ast.NodeVisitor):
    """Evaluate a limited subset of Python expressions safely."""

    allowed_binops = {
        ast.Add: lambda a, b: a + b,
        ast.Sub: lambda a, b: a - b,
        ast.Mult: lambda a, b: a * b,
        ast.Div: lambda a, b: a / b,
        ast.FloorDiv: lambda a, b: a // b,
        ast.Mod: lambda a, b: a % b,
        ast.Pow: lambda a, b: a**b,
    }
    allowed_unaryops = {
        ast.UAdd: lambda a: +a,
        ast.USub: lambda a: -a,
    }

    def visit_Expression(self, node: ast.Expression) -> float:
        return self.visit(node.body)

    def visit_Constant(self, node: ast.Constant) -> float:
        if isinstance(node.value, (int, float)):
            return float(node.value)
        raise ValueError("Only numeric constants are allowed.")

    def visit_BinOp(self, node: ast.BinOp) -> float:
        op_type = type(node.op)
        if op_type not in self.allowed_binops:
            raise ValueError("Unsupported operator.")
        return self.allowed_binops[op_type](self.visit(node.left), self.visit(node.right))

    def visit_UnaryOp(self, node: ast.UnaryOp) -> float:
        op_type = type(node.op)
        if op_type not in self.allowed_unaryops:
            raise ValueError("Unsupported unary operator.")
        return self.allowed_unaryops[op_type](self.visit(node.operand))

    def generic_visit(self, node: ast.AST) -> Any:
        raise ValueError(f"Disallowed expression: {node.__class__.__name__}")


@dataclass
class JarvisAI:
    """A simple local Jarvis-style assistant with useful built-in skills."""

    notes_path: Path = field(default_factory=lambda: Path("jarvis_notes.json"))

    def process(self, message: str) -> str:
        text = message.strip()
        lowered = text.lower()

        if not text:
            return "I didn't catch that. Ask me for time, date, calculation, or notes."

        if lowered in {"hi", "hello", "hey", "jarvis"}:
            return "Hello! I'm Jarvis. I can tell time/date, calculate, and manage notes."

        if "time" in lowered:
            return f"Current time: {datetime.now().strftime('%H:%M:%S')}"

        if "date" in lowered or "day" in lowered:
            return f"Today's date: {datetime.now().strftime('%Y-%m-%d')}"

        if lowered.startswith("calculate "):
            expr = text[len("calculate ") :].strip()
            return self._handle_calculation(expr)

        if lowered.startswith("note add "):
            note = text[len("note add ") :].strip()
            return self._add_note(note)

        if lowered in {"note list", "notes", "list notes"}:
            return self._list_notes()

        if lowered.startswith("note clear"):
            return self._clear_notes()

        return (
            "I can help with: `time`, `date`, `calculate <expression>`, "
            "`note add <text>`, `note list`, `note clear`."
        )

    def _handle_calculation(self, expression: str) -> str:
        if not expression:
            return "Please provide an expression, e.g., calculate (2 + 3) * 4"
        try:
            tree = ast.parse(expression, mode="eval")
            result = SafeMathEvaluator().visit(tree)
            if result.is_integer():
                return f"Result: {int(result)}"
            return f"Result: {result}"
        except Exception as exc:  # user input handling
            return f"I couldn't calculate that safely: {exc}"

    def _load_notes(self) -> list[str]:
        if not self.notes_path.exists():
            return []
        with self.notes_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list) and all(isinstance(x, str) for x in data):
            return data
        return []

    def _save_notes(self, notes: list[str]) -> None:
        with self.notes_path.open("w", encoding="utf-8") as f:
            json.dump(notes, f, indent=2)

    def _add_note(self, note: str) -> str:
        if not note:
            return "Please provide note text after `note add`."
        notes = self._load_notes()
        notes.append(note)
        self._save_notes(notes)
        return f"Saved note #{len(notes)}."

    def _list_notes(self) -> str:
        notes = self._load_notes()
        if not notes:
            return "No notes saved yet."
        return "\n".join(f"{idx}. {note}" for idx, note in enumerate(notes, start=1))

    def _clear_notes(self) -> str:
        self._save_notes([])
        return "All notes cleared."
