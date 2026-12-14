import chatdns
from importlib.metadata import entry_points
from pathlib import Path

from click.testing import CliRunner

from chatdns.cli import main


def test_version():
    assert chatdns.__version__ == "0.1.12"


def test_cli_version():
    result = CliRunner().invoke(main, ["--version"])
    assert result.exit_code == 0, result.output
    assert "ChatDNS, version 0.1.12" in result.output


def test_cli_help_lists_tree_option():
    result = CliRunner().invoke(main, ["--help"])

    assert result.exit_code == 0, result.output
    assert "--tree" in result.output
    assert "--tree-brief" in result.output


def test_cli_tree_renders_registered_command_surface():
    result = CliRunner().invoke(main, ["--tree"])

    assert result.exit_code == 0, result.output
    assert "chatdns" in result.output
    assert "├── --help" in result.output
    assert "├── --version" in result.output
    assert "├── --tree" in result.output
    assert "├── --tree-brief" in result.output
    assert "--env ENV-PROFILE" in result.output
    assert "--chatarch-home CHATARCH-HOME" in result.output
    assert "ddns [FULL-DOMAIN]" in result.output
    assert "set [FULL-DOMAIN]" in result.output
    assert "records [TARGET]" in result.output
    assert "delete [FULL-DOMAIN]" in result.output
    assert "cert" in result.output
    assert "cert apply" not in result.output
    assert "apply" in result.output
    assert "manifest" in result.output
    assert "validate" in result.output
    assert "hello" not in result.output.lower()


def test_cli_tree_brief_omits_parameter_signatures():
    result = CliRunner().invoke(main, ["--tree-brief"])

    assert result.exit_code == 0, result.output
    assert "apply  # Apply or renew certificates" in result.output
    assert "ddns  # Run dynamic DNS updates" in result.output
    assert "[--domain DOMAINS]" not in result.output
    assert "[FULL-DOMAIN]" not in result.output
    assert "--env  # ChatEnv profile name" in result.output


def test_chatenv_config_entry_point_registered():
    entries = [ep for ep in entry_points(group="chatenv.configs") if ep.name == "chatdns"]
    assert len(entries) == 1
    assert entries[0].value == "chatdns.config"


def test_chatenv_config_classes():
    from chatdns.config import AliyunConfig, ChatDNSConfig, TencentConfig

    assert ChatDNSConfig._aliases == ["chatdns", "dns"]
    assert ChatDNSConfig._storage_dir == "ChatDNS"
    assert ChatDNSConfig.CHATDNS_PROVIDER.default == "aliyun"
    assert ChatDNSConfig.CHATDNS_CERT_DIR.default is None
    assert AliyunConfig._aliases == ["ali", "aliyun", "alidns"]
    assert TencentConfig._aliases == ["tencent", "tx", "tencent-dns"]
    assert AliyunConfig._storage_dir == "Aliyun"
    assert TencentConfig._storage_dir == "Tencent"
    assert AliyunConfig.ALIBABA_CLOUD_REGION_ID.value == "cn-hangzhou"
    assert TencentConfig.TENCENT_REGION_ID.value == "ap-guangzhou"
    assert AliyunConfig.ALIBABA_CLOUD_ACCESS_KEY_SECRET.is_sensitive is True
    assert TencentConfig.TENCENT_SECRET_KEY.is_sensitive is True


def test_documentation_uses_case_sensitive_pages_path():
    root = Path(__file__).resolve().parents[1]
    expected = "https://arch.gh.wzhecnu.cn/ChatDNS/"

    assert f'Documentation = "{expected}"' in (root / "pyproject.toml").read_text(encoding="utf-8")
    assert f"site_url: {expected}" in (root / "mkdocs.yml").read_text(encoding="utf-8")


def test_public_api_exports_dns_helpers():
    assert chatdns.DNSClient is not None
    assert chatdns.AliyunDNSClient is not None
    assert chatdns.TencentDNSClient is not None
    assert chatdns.DynamicIPUpdater is not None
    assert chatdns.SSLCertUpdater is not None
    assert chatdns.create_dns_client is not None
    assert chatdns.split_full_domain("a.b.example.com") == ("example.com", "a.b")
