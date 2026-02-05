from __future__ import annotations

from pathlib import Path

from .assistant import JarvisAI


def main() -> None:
    print("Jarvis AI ready. Type 'exit' to quit.")
    assistant = JarvisAI(notes_path=Path("jarvis_notes.json"))

    while True:
        try:
            user_input = input("You> ")
        except EOFError:
            print("\nJarvis> Goodbye.")
            break

        if user_input.strip().lower() in {"exit", "quit"}:
            print("Jarvis> Goodbye.")
            break

        print(f"Jarvis> {assistant.process(user_input)}")


if __name__ == "__main__":
    main()
