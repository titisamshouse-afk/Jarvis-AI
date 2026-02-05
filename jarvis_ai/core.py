from __future__ import annotations

from datetime import datetime, timezone

from .os_controller import JarvisOSController


class JarvisCore:
    """Jarvis intent router and response engine."""

    def __init__(self, controller: JarvisOSController | None = None) -> None:
        self.controller = controller or JarvisOSController()

    def ask(self, message: str) -> dict[str, str | dict[str, str | int]]:
        prompt = message.strip().lower()

        if not prompt:
            return {"intent": "empty", "response": "Please provide a command or question."}

        if "status" in prompt:
            status = self.controller.status()
            return {
                "intent": "status",
                "response": (
                    "Jarvis OS operational. "
                    f"Services: {status['services_running']} running / {status['services_total']} total."
                ),
                "data": status,
            }

        if "time" in prompt:
            return {
                "intent": "time",
                "response": f"Current UTC time is {datetime.now(timezone.utc).isoformat()}.",
            }

        if prompt.startswith("echo "):
            return {
                "intent": "echo",
                "response": message[5:].strip() or "",
            }

        return {
            "intent": "fallback",
            "response": (
                "I can handle: status, time, and echo <message>. "
                "Use API service endpoints to manage Jarvis OS services."
            ),
        }
