# Proxmox Compatibility Guide

This project is designed to run cleanly inside a Proxmox VM or LXC, and includes deterministic `qm` provisioning commands.

## Recommended architecture

- Proxmox node hosts one Ubuntu VM named `jarvis-core`
- VM runs Python API service via `uvicorn`
- Optional reverse proxy (Nginx/Caddy)

## Build a reusable cloud template

Example workflow (run on Proxmox host):

```bash
qm create 9000 --name ubuntu-2204-cloud --memory 2048 --cores 2 --net0 virtio,bridge=vmbr0
qm importdisk 9000 /var/lib/vz/template/iso/ubuntu-22.04-server-cloudimg-amd64.img local-lvm
qm set 9000 --scsihw virtio-scsi-pci --scsi0 local-lvm:vm-9000-disk-0
qm set 9000 --ide2 local-lvm:cloudinit
qm set 9000 --boot c --bootdisk scsi0
qm set 9000 --serial0 socket --vga serial0
qm template 9000
```

## Clone VM for Jarvis

```bash
qm clone 9000 120 --name jarvis-core --full true
qm set 120 --memory 4096 --cores 4
qm set 120 --ipconfig0 ip=dhcp
qm start 120
```

## Install Jarvis inside VM

```bash
sudo apt update && sudo apt install -y python3-venv git
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
uvicorn jarvis_ai.api:app --host 0.0.0.0 --port 8080
```

## Hardening recommendations

- Restrict API access to internal network/VPN
- Use API auth in front of FastAPI
- Keep a Proxmox snapshot before upgrades
