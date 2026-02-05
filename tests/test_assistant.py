from pathlib import Path

from jarvis_ai import JarvisAI


def test_calculate_expression():
    bot = JarvisAI(notes_path=Path("/tmp/notes_test_calc.json"))
    assert bot.process("calculate (2 + 3) * 4") == "Result: 20"


def test_notes_round_trip(tmp_path: Path):
    notes_file = tmp_path / "notes.json"
    bot = JarvisAI(notes_path=notes_file)

    assert bot.process("note list") == "No notes saved yet."
    assert bot.process("note add buy milk") == "Saved note #1."
    assert bot.process("note add call mom") == "Saved note #2."
    assert bot.process("note list") == "1. buy milk\n2. call mom"
    assert bot.process("note clear") == "All notes cleared."
    assert bot.process("note list") == "No notes saved yet."
