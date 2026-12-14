"""Read local IPv4 addresses for both the CLI and DDNS."""

import ipaddress
import socket
import sys
from collections.abc import Iterator


def _ipv4_addresses() -> Iterator[str]:
    if sys.platform == "win32":
        import psutil

        for addresses in psutil.net_if_addrs().values():
            for entry in addresses:
                if entry.family == socket.AF_INET:
                    yield entry.address
    else:
        import netifaces

        for iface in netifaces.interfaces():
            if iface != "lo":
                for entry in netifaces.ifaddresses(iface).get(netifaces.AF_INET, []):
                    yield entry["addr"]


def local_ip_candidates(cidr: str | None = None) -> list[str]:
    network = ipaddress.ip_network(cidr, strict=False) if cidr else None
    candidates = []
    for ip in _ipv4_addresses():
        if ip.startswith("127."):
            continue
        if network is not None:
            if ipaddress.ip_address(ip) in network:
                candidates.append(ip)
        elif ip.startswith(("192.168.", "10.", "172.", "100.")):
            candidates.append(ip)
    return candidates
