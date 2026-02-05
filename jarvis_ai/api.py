from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .core import JarvisCore
from .os_controller import ManagedService
from .proxmox import ProxmoxVMConfig, generate_qm_plan

app = FastAPI(title="Jarvis AI OS", version="0.1.0")

_core = JarvisCore()


class AskRequest(BaseModel):
    message: str = Field(..., min_length=1)


class ServiceCreateRequest(BaseModel):
    name: str = Field(..., min_length=2)
    description: str = Field(..., min_length=3)


class ProxmoxPlanRequest(BaseModel):
    vmid: int
    name: str
    memory: int
    cores: int
    disk_gb: int
    bridge: str = "vmbr0"
    image: str = "local:iso/ubuntu-22.04-server-cloudimg-amd64.img"


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "system": "jarvis-ai-os"}


@app.post("/ask")
def ask(req: AskRequest) -> dict:
    return _core.ask(req.message)


@app.get("/services")
def list_services() -> list[dict[str, str]]:
    services: list[ManagedService] = _core.controller.list_services()
    return [
        {
            "name": s.name,
            "description": s.description,
            "state": s.state.value,
            "updated_at": s.updated_at,
        }
        for s in services
    ]


@app.post("/services")
def add_service(req: ServiceCreateRequest) -> dict[str, str]:
    try:
        service = _core.controller.add_service(req.name, req.description)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "name": service.name,
        "description": service.description,
        "state": service.state.value,
        "updated_at": service.updated_at,
    }


@app.post("/services/{name}/start")
def start_service(name: str) -> dict[str, str]:
    try:
        service = _core.controller.start_service(name)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return {
        "name": service.name,
        "state": service.state.value,
        "updated_at": service.updated_at,
    }


@app.post("/services/{name}/stop")
def stop_service(name: str) -> dict[str, str]:
    try:
        service = _core.controller.stop_service(name)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return {
        "name": service.name,
        "state": service.state.value,
        "updated_at": service.updated_at,
    }


@app.post("/proxmox/plan")
def proxmox_plan(req: ProxmoxPlanRequest) -> dict[str, list[str]]:
    config = ProxmoxVMConfig(**req.model_dump())
    try:
        commands = generate_qm_plan(config)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"commands": commands}
