import pytest

from jarvis_ai.proxmox import ProxmoxVMConfig, generate_qm_plan


def test_generate_plan_has_template_command() -> None:
    cfg = ProxmoxVMConfig(vmid=120, name="jarvis-core", memory=4096, cores=4, disk_gb=40)
    commands = generate_qm_plan(cfg)
    assert any(cmd.startswith("qm template 120") for cmd in commands)


def test_invalid_vmid_fails() -> None:
    cfg = ProxmoxVMConfig(vmid=1, name="jarvis-core", memory=4096, cores=4, disk_gb=40)
    with pytest.raises(ValueError):
        generate_qm_plan(cfg)
