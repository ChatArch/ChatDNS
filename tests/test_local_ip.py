import socket
import sys
from types import SimpleNamespace
from unittest.mock import patch

from click.testing import CliRunner

from chatdns import DynamicIPUpdater, local_ip
from chatdns.cli import main


def test_windows_local_ip_and_ddns_use_the_same_ipv4_addresses(monkeypatch):
    def addresses():
        return {
            "Loopback": [SimpleNamespace(family=socket.AF_INET, address="127.0.0.1")],
            "Ethernet": [
                SimpleNamespace(family=socket.AF_INET6, address="::1"),
                SimpleNamespace(family=socket.AF_INET, address="10.0.0.5"),
                SimpleNamespace(family=socket.AF_INET, address="192.168.1.5"),
            ],
        }

    monkeypatch.setattr(local_ip, "sys", SimpleNamespace(platform="win32"))
    monkeypatch.setitem(sys.modules, "psutil", SimpleNamespace(net_if_addrs=addresses))
    monkeypatch.setitem(sys.modules, "netifaces", None)
    assert local_ip.local_ip_candidates("0.0.0.0/0") == ["10.0.0.5", "192.168.1.5"]
    cidr = "192.168.1.0/24"
    result = CliRunner().invoke(main, ["ip", "--type", "local", "--local-ip-cidr", cidr])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == "192.168.1.5"
    with patch("chatdns.ip_updater.create_dns_client"):
        updater = DynamicIPUpdater("example.com", "www", ip_type="local", local_ip_cidr=cidr)
        assert updater.get_local_ip() == result.output.strip()


def test_non_windows_keeps_netifaces_and_default_filters(monkeypatch):
    fake = SimpleNamespace(
        AF_INET=socket.AF_INET,
        interfaces=lambda: ["lo", "eth0"],
        ifaddresses=lambda iface: {
            socket.AF_INET: [{"addr": "203.0.113.1"}, {"addr": "10.0.0.2"}]
        },
    )
    monkeypatch.setattr(local_ip, "sys", SimpleNamespace(platform="linux"))
    monkeypatch.setitem(sys.modules, "netifaces", fake)
    monkeypatch.setitem(sys.modules, "psutil", None)
    assert local_ip.local_ip_candidates() == ["10.0.0.2"]
    assert local_ip.local_ip_candidates("203.0.113.0/24") == ["203.0.113.1"]
    assert local_ip.local_ip_candidates("192.168.0.0/16") == []


def test_invalid_cidr_reports_a_cli_error():
    result = CliRunner().invoke(main, ["ip", "--type", "local", "--local-ip-cidr", "invalid"])
    assert result.exit_code == 1
    assert "无效的网段格式: invalid" in result.output
