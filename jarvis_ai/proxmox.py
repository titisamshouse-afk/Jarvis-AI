from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ProxmoxVMConfig:
    vmid: int
    name: str
    memory: int
    cores: int
    disk_gb: int
    bridge: str = "vmbr0"
    image: str = "local:iso/ubuntu-22.04-server-cloudimg-amd64.img"

    def validate(self) -> None:
        if self.vmid < 100:
            raise ValueError("vmid should be >= 100 for typical Proxmox installations")
        if self.memory < 1024:
            raise ValueError("memory must be at least 1024 MB")
        if self.cores < 1:
            raise ValueError("cores must be >= 1")
        if self.disk_gb < 8:
            raise ValueError("disk_gb must be >= 8")
        if not self.name.replace("-", "").isalnum():
            raise ValueError("name must be alphanumeric with optional hyphens")


def generate_qm_plan(config: ProxmoxVMConfig) -> list[str]:
    """Generate deterministic qm commands for provisioning a Jarvis VM."""
    config.validate()
    return [
        f"qm create {config.vmid} --name {config.name} --memory {config.memory} --cores {config.cores} --net0 virtio,bridge={config.bridge}",
        f"qm importdisk {config.vmid} {config.image} local-lvm",
        f"qm set {config.vmid} --scsihw virtio-scsi-pci --scsi0 local-lvm:vm-{config.vmid}-disk-0",
        f"qm set {config.vmid} --boot c --bootdisk scsi0",
        f"qm set {config.vmid} --ide2 local-lvm:cloudinit",
        f"qm set {config.vmid} --serial0 socket --vga serial0",
        f"qm resize {config.vmid} scsi0 {config.disk_gb}G",
        f"qm template {config.vmid}",
    ]
