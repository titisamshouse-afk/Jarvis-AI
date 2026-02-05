from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class ServiceState(str, Enum):
    STOPPED = "stopped"
    RUNNING = "running"


@dataclass
class ManagedService:
    name: str
    description: str
    state: ServiceState = ServiceState.STOPPED
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def set_state(self, new_state: ServiceState) -> None:
        self.state = new_state
        self.updated_at = datetime.now(timezone.utc).isoformat()


class JarvisOSController:
    """Simple in-memory service controller for the Jarvis runtime."""

    def __init__(self) -> None:
        self._services: dict[str, ManagedService] = {}

    def add_service(self, name: str, description: str) -> ManagedService:
        if name in self._services:
            raise ValueError(f"Service '{name}' already exists")
        service = ManagedService(name=name, description=description)
        self._services[name] = service
        return service

    def list_services(self) -> list[ManagedService]:
        return sorted(self._services.values(), key=lambda s: s.name)

    def start_service(self, name: str) -> ManagedService:
        service = self._require(name)
        service.set_state(ServiceState.RUNNING)
        return service

    def stop_service(self, name: str) -> ManagedService:
        service = self._require(name)
        service.set_state(ServiceState.STOPPED)
        return service

    def restart_service(self, name: str) -> ManagedService:
        service = self._require(name)
        service.set_state(ServiceState.RUNNING)
        return service

    def status(self) -> dict[str, str | int]:
        running = sum(1 for svc in self._services.values() if svc.state == ServiceState.RUNNING)
        return {
            "services_total": len(self._services),
            "services_running": running,
            "services_stopped": len(self._services) - running,
        }

    def _require(self, name: str) -> ManagedService:
        service = self._services.get(name)
        if not service:
            raise ValueError(f"Service '{name}' does not exist")
        return service
