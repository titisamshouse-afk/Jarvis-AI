# Jarvis AI

A lightweight, local Jarvis-style assistant that works out of the box.

## Features

- Conversational greeting
- Time and date responses
- Safe arithmetic calculation via `calculate <expression>`
- Persistent notes with:
  - `note add <text>`
  - `note list`
  - `note clear`

## Run

```bash
python -m pip install -e .
jarvis
```

Example:

```text
You> calculate (2 + 3) * 4
Jarvis> Result: 20
```
