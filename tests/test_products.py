"""Tests for product catalog config, repo scanning, security confinement, and snapshots."""

from __future__ import annotations

from pathlib import Path

import pytest

from gtm_agent.config import ProductEntry, load_products, save_products
from gtm_agent.products import (
    read_product_doc,
    scan_product,
    search_product_files,
    sync_product_snapshot,
)


def test_save_and_load_products(tmp_path: Path) -> None:
    cfg = tmp_path / "products.yaml"
    entries = [
        ProductEntry(
            slug="alpha",
            name="AlphaApp",
            local_path=str(tmp_path),
            url="https://alpha.example.com",
            tagline="Fast analytics",
            stage="ga",
        )
    ]
    save_products(entries, config_path=cfg)
    loaded = load_products(config_path=cfg)
    assert len(loaded) == 1
    assert loaded[0].slug == "alpha"
    assert loaded[0].name == "AlphaApp"


def test_scan_and_security_exclusions(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("gtm_agent.products.snapshots_dir", lambda: tmp_path / "snaps")

    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "README.md").write_text("# DemoProduct\nAutomates deployments.\n", encoding="utf-8")
    (repo / "pyproject.toml").write_text(
        '[project]\nname = "demo"\nversion = "0.1.0"\n', encoding="utf-8"
    )
    (repo / ".env").write_text("SECRET_KEY=supersecret\n", encoding="utf-8")
    (repo / "id_rsa").write_text("PRIVATE KEY", encoding="utf-8")
    (repo / "node_modules").mkdir()
    (repo / "node_modules" / "junk.js").write_text("ignored", encoding="utf-8")

    entry = ProductEntry(slug="demo", name="Demo", local_path=str(repo))
    scanned = scan_product(entry)

    assert scanned["source"] == "local"
    assert "Python" in scanned["detected_stack"]
    assert "README.md" in scanned["doc_files"]
    assert ".env" not in scanned["sample_files"]
    assert "id_rsa" not in scanned["sample_files"]
    assert all("node_modules" not in f for f in scanned["sample_files"])

    with pytest.raises(ValueError, match="escapes"):
        read_product_doc(entry, "../../etc/passwd")

    with pytest.raises(ValueError, match="sensitive"):
        read_product_doc(entry, ".env")

    matches = search_product_files(entry, "deployments")
    assert len(matches) == 1
    assert matches[0]["file"] == "README.md"


def test_snapshot_sync_and_fallback(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    snap_dir = tmp_path / "product_snapshots"
    monkeypatch.setattr("gtm_agent.products.snapshots_dir", lambda: snap_dir)

    repo = tmp_path / "myrepo"
    repo.mkdir()
    (repo / "README.md").write_text("# CloudTool\nShips faster.\n", encoding="utf-8")

    entry = ProductEntry(slug="cloudtool", name="CloudTool", local_path=str(repo))
    snap_path = sync_product_snapshot(entry)
    assert snap_path.is_file()
    assert "CloudTool" in snap_path.read_text(encoding="utf-8")

    # Simulate deployed container where local_path no longer exists
    missing_entry = ProductEntry(
        slug="cloudtool", name="CloudTool", local_path="/nonexistent/mac/path"
    )
    fallback = scan_product(missing_entry)
    assert fallback["source"] == "snapshot"
    assert "Ships faster." in fallback["snapshot_summary"]
    assert "readme excerpt" in {sec["section"] for sec in fallback["snapshot_sections"]}
