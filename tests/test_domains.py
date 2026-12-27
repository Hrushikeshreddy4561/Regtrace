from pathlib import Path

import pytest

from src.regtrace.core.domains import DomainConfigError, DomainLoader


def test_loads_kyc_and_payment_auth_from_yaml() -> None:
    loader = DomainLoader()

    kyc = loader.load("kyc")
    payment_auth = loader.load("payment_auth")

    assert kyc.display_name == "Know Your Customer"
    assert kyc.policy_path == kyc.domain_dir / "policies" / "policy.md"
    assert payment_auth.display_name == "Payment Authorization"
    assert payment_auth.ground_truth_path == (
        payment_auth.domain_dir / "ground_truth" / "candidates.csv"
    )
    assert {domain.name for domain in loader.load_all()} >= {"kyc", "payment_auth"}


def test_new_domain_is_discovered_from_its_config_without_code_changes(
    tmp_path: Path,
) -> None:
    domain_dir = tmp_path / "new_domain"
    domain_dir.mkdir()
    (domain_dir / "config.yaml").write_text(
        "name: new_domain\n"
        "display_name: New Domain\n"
        "description: A domain configured without adding loader code.\n"
        "paths:\n"
        "  manifest: manifest.csv\n"
        "  graph: graph.yaml\n"
        "  policy: policies/policy.md\n"
        "  ground_truth: ground_truth/candidates.csv\n",
        encoding="utf-8",
    )

    domains = DomainLoader(tmp_path).load_all()

    assert len(domains) == 1
    assert domains[0].name == "new_domain"


@pytest.mark.parametrize("name", ["../kyc", "PaymentAuth", "bad-name"])
def test_rejects_invalid_domain_directory_names(name: str) -> None:
    with pytest.raises(DomainConfigError, match="domain name"):
        DomainLoader().load(name)


def test_rejects_domain_paths_that_escape_the_domain_directory(
    tmp_path: Path,
) -> None:
    domain_dir = tmp_path / "unsafe"
    domain_dir.mkdir()
    (domain_dir / "config.yaml").write_text(
        "name: unsafe\n"
        "display_name: Unsafe\n"
        "description: Invalid path test.\n"
        "paths:\n"
        "  manifest: ../manifest.csv\n"
        "  graph: graph.yaml\n"
        "  policy: policies/policy.md\n"
        "  ground_truth: ground_truth/candidates.csv\n",
        encoding="utf-8",
    )

    with pytest.raises(DomainConfigError, match="domain data paths"):
        DomainLoader(tmp_path).load("unsafe")


def test_rejects_config_name_that_does_not_match_its_directory(
    tmp_path: Path,
) -> None:
    domain_dir = tmp_path / "kyc"
    domain_dir.mkdir()
    (domain_dir / "config.yaml").write_text(
        "name: another_domain\n"
        "display_name: Mismatch\n"
        "description: Invalid identity test.\n"
        "paths:\n"
        "  manifest: manifest.csv\n"
        "  graph: graph.yaml\n"
        "  policy: policies/policy.md\n"
        "  ground_truth: ground_truth/candidates.csv\n",
        encoding="utf-8",
    )

    with pytest.raises(DomainConfigError, match="does not match directory"):
        DomainLoader(tmp_path).load("kyc")
