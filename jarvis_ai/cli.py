from __future__ import annotations

import argparse
import json

from .core import JarvisCore
from .proxmox import ProxmoxVMConfig, generate_qm_plan


core = JarvisCore()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Jarvis AI OS CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    ask = sub.add_parser("ask", help="Ask Jarvis a question/command")
    ask.add_argument("message")

    svc = sub.add_parser("service", help="Manage Jarvis services")
    svc_sub = svc.add_subparsers(dest="service_command", required=True)

    add = svc_sub.add_parser("add")
    add.add_argument("name")
    add.add_argument("description")

    start = svc_sub.add_parser("start")
    start.add_argument("name")

    stop = svc_sub.add_parser("stop")
    stop.add_argument("name")

    svc_sub.add_parser("list")

    plan = sub.add_parser("proxmox-plan", help="Create Proxmox qm provisioning plan")
    plan.add_argument("--vmid", type=int, required=True)
    plan.add_argument("--name", required=True)
    plan.add_argument("--memory", type=int, required=True)
    plan.add_argument("--cores", type=int, required=True)
    plan.add_argument("--disk-gb", type=int, required=True)
    plan.add_argument("--bridge", default="vmbr0")
    plan.add_argument("--image", default="local:iso/ubuntu-22.04-server-cloudimg-amd64.img")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "ask":
        print(json.dumps(core.ask(args.message), indent=2))
        return

    if args.command == "service":
        if args.service_command == "add":
            print(core.controller.add_service(args.name, args.description))
            return
        if args.service_command == "start":
            print(core.controller.start_service(args.name))
            return
        if args.service_command == "stop":
            print(core.controller.stop_service(args.name))
            return
        if args.service_command == "list":
            print(core.controller.list_services())
            return

    if args.command == "proxmox-plan":
        config = ProxmoxVMConfig(
            vmid=args.vmid,
            name=args.name,
            memory=args.memory,
            cores=args.cores,
            disk_gb=args.disk_gb,
            bridge=args.bridge,
            image=args.image,
        )
        print("\n".join(generate_qm_plan(config)))


if __name__ == "__main__":
    main()
