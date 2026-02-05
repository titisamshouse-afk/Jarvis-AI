# Jarvis AI OS (Proxmox Ready)

Jarvis AI OS is a practical starter platform for a **working Jarvis-like assistant** with a lightweight control-plane ("Jarvis OS") that manages services and can be deployed on **Proxmox VE**.

## What this includes

- A working FastAPI service for Jarvis interactions
- A Jarvis OS controller that can register/start/stop/restart managed services
- A Proxmox compatibility module that generates VM provisioning plans (`qm` commands)
- API + CLI entrypoints
- Tests for core behavior

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
uvicorn jarvis_ai.api:app --reload --port 8080
```

Then test:

```bash
curl http://127.0.0.1:8080/health
curl -X POST http://127.0.0.1:8080/ask -H 'Content-Type: application/json' -d '{"message":"status"}'
```

## CLI

```bash
python -m jarvis_ai.cli ask "what time is it"
python -m jarvis_ai.cli service add speech-engine "text-to-speech runtime"
python -m jarvis_ai.cli service list
python -m jarvis_ai.cli proxmox-plan --vmid 120 --name jarvis-core --memory 4096 --cores 4 --disk-gb 40
```

## Proxmox deployment

See [docs/proxmox.md](docs/proxmox.md) for template and VM provisioning details.

## Architecture

- `jarvis_ai/core.py` — assistant request handling and intent routing
- `jarvis_ai/os_controller.py` — service lifecycle and state management
- `jarvis_ai/proxmox.py` — Proxmox VM plan generation and compatibility checks
- `jarvis_ai/api.py` — REST interface
- `jarvis_ai/cli.py` — command line operations

## Notes

This is a secure-by-default starter:

- no arbitrary shell execution from chat requests
- explicit service registry in Jarvis OS
- deterministic provisioning plans for Proxmox

