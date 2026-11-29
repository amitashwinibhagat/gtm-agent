"""Safe local codebase scanner, reader, searcher, and snapshot generator."""

from __future__ import annotations

import fnmatch
import json
import os
import subprocess
import tomllib
from pathlib import Path
from typing import Any

from gtm_agent.config import (
    ProductEntry,
    resolve_confined_path,
    resolve_product_local_path,
    snapshots_dir,
)

IGNORED_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "dist",
    "build",
    ".next",
    "target",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
}

IGNORED_LOCKFILES = {
    "uv.lock",
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "Cargo.lock",
    "poetry.lock",
}

SENSITIVE_PATTERNS = (
    ".env",
    ".env.*",
    "*.pem",
    "*.key",
    "*.p12",
    "*.pfx",
    "*secret*",
    "credentials*",
    "id_rsa*",
    "id_ed25519*",
)

TEXT_EXTENSIONS = {
    ".md",
    ".mdx",
    ".txt",
    ".rst",
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".rs",
    ".go",
    ".java",
    ".rb",
    ".php",
    ".html",
    ".css",
    ".sql",
    ".sh",
}

MAX_FILE_BYTES = 512 * 1024


def is_sensitive_filename(path: Path) -> bool:
    """Return True if a filename matches sensitive/secret patterns."""
    name = path.name.lower()
    return any(fnmatch.fnmatch(name, pat) for pat in SENSITIVE_PATTERNS)


def _is_binary_bytes(sample: bytes) -> bool:
    return b"\x00" in sample


def _iter_safe_files(root: Path, max_files: int = 400) -> list[Path]:
    """Walk `root` respecting ignore rules and sensitive-file exclusions."""
    collected: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(
            d for d in dirnames if d not in IGNORED_DIRS and not d.startswith(".git")
        )
        for fname in sorted(filenames):
            if fname in IGNORED_LOCKFILES:
                continue
            fpath = Path(dirpath) / fname
            if is_sensitive_filename(fpath):
                continue
            collected.append(fpath)
            if len(collected) >= max_files:
                return collected
    return collected


def _detect_manifests(root: Path) -> tuple[list[str], dict[str, Any]]:
    """Detect tech stack and extract manifest metadata."""
    stack: list[str] = []
    meta: dict[str, Any] = {}

    pkg_json = root / "package.json"
    if pkg_json.is_file():
        stack.append("Node.js / TypeScript/JS")
        try:
            data = json.loads(pkg_json.read_text(encoding="utf-8", errors="replace"))
            meta["package_json"] = {
                "name": data.get("name"),
                "version": data.get("version"),
                "description": data.get("description"),
                "scripts": list((data.get("scripts") or {}).keys())[:15],
                "dependencies": list((data.get("dependencies") or {}).keys())[:25],
            }
        except Exception:
            pass

    pyproject = root / "pyproject.toml"
    if pyproject.is_file():
        stack.append("Python")
        try:
            data = tomllib.loads(pyproject.read_text(encoding="utf-8", errors="replace"))
            proj = data.get("project", {})
            meta["pyproject_toml"] = {
                "name": proj.get("name"),
                "version": proj.get("version"),
                "description": proj.get("description"),
                "dependencies": (proj.get("dependencies") or [])[:25],
            }
        except Exception:
            pass

    if (root / "Cargo.toml").is_file():
        stack.append("Rust")
    if (root / "go.mod").is_file():
        stack.append("Go")
    if (root / "Dockerfile").is_file():
        stack.append("Docker")

    return stack, meta


def _recent_git_commits(root: Path, limit: int = 10) -> list[str]:
    """Return recent git commit subjects if `root` is a git repo."""
    if not (root / ".git").exists():
        return []
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "log", f"-n{limit}", "--oneline"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if proc.returncode == 0:
            return [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    except Exception:
        pass
    return []


def product_availability(entry: ProductEntry) -> str:
    """Return 'local', 'snapshot', or 'missing'."""
    local_root = resolve_product_local_path(entry)
    if local_root and local_root.is_dir():
        return "local"
    snap = snapshots_dir() / f"{entry.slug}.md"
    if snap.is_file():
        return "snapshot"
    return "missing"


def scan_product(entry: ProductEntry) -> dict[str, Any]:
    """Scan a product's local codebase or fall back to its synced snapshot."""
    local_root = resolve_product_local_path(entry)
    snap_path = snapshots_dir() / f"{entry.slug}.md"

    if local_root and local_root.is_dir():
        files = _iter_safe_files(local_root, max_files=400)
        rel_files = [str(f.relative_to(local_root)) for f in files]
        top_level = sorted(
            p.name
            for p in local_root.iterdir()
            if p.name not in IGNORED_DIRS and not is_sensitive_filename(p)
        )
        doc_files = [
            rf
            for rf in rel_files
            if rf.lower().endswith((".md", ".mdx", ".rst", ".txt"))
            or rf.lower().startswith("docs/")
        ]
        stack, manifest_meta = _detect_manifests(local_root)
        commits = _recent_git_commits(local_root)

        readme_excerpt = ""
        for candidate in ("README.md", "README.rst", "README.txt", "README"):
            readme_path = local_root / candidate
            if readme_path.is_file():
                readme_excerpt = readme_path.read_text(
                    encoding="utf-8", errors="replace"
                )[:4000]
                break

        return {
            "slug": entry.slug,
            "name": entry.name,
            "source": "local",
            "local_path": str(local_root),
            "url": entry.url,
            "tagline": entry.tagline,
            "stage": entry.stage,
            "notes": entry.notes,
            "detected_stack": stack,
            "manifests": manifest_meta,
            "top_level_entries": top_level[:40],
            "doc_files": doc_files[:50],
            "sample_files": rel_files[:80],
            "total_scanned_files": len(rel_files),
            "recent_commits": commits,
            "readme_excerpt": readme_excerpt,
        }

    if snap_path.is_file():
        return {
            "slug": entry.slug,
            "name": entry.name,
            "source": "snapshot",
            "snapshot_path": str(snap_path),
            "url": entry.url,
            "tagline": entry.tagline,
            "stage": entry.stage,
            "notes": entry.notes,
            "snapshot_markdown": snap_path.read_text(encoding="utf-8", errors="replace"),
        }

    return {
        "slug": entry.slug,
        "name": entry.name,
        "source": "missing",
        "local_path": entry.local_path,
        "url": entry.url,
        "tagline": entry.tagline,
        "stage": entry.stage,
        "notes": entry.notes,
        "error": (
            f"Local path {entry.local_path!r} was not found and no snapshot exists at "
            f"{snap_path}. Update products.yaml or run `uv run python main.py sync-products`."
        ),
    }


def read_product_doc(
    entry: ProductEntry, relative_path: str, max_chars: int = 12000
) -> str:
    """Safely read a non-sensitive text file from a product's repo or snapshot."""
    local_root = resolve_product_local_path(entry)
    if local_root and local_root.is_dir():
        target = resolve_confined_path(local_root, relative_path)
        if is_sensitive_filename(target):
            raise ValueError(f"Refusing to read sensitive file: {relative_path!r}")
        if not target.is_file():
            raise FileNotFoundError(
                f"File not found in {entry.slug}: {relative_path!r}"
            )
        raw = target.read_bytes()
        if len(raw) > MAX_FILE_BYTES:
            raw = raw[:MAX_FILE_BYTES]
        if _is_binary_bytes(raw[:1024]):
            raise ValueError(f"Cannot read binary file: {relative_path!r}")
        text = raw.decode("utf-8", errors="replace")
        if len(text) > max_chars:
            return text[:max_chars] + f"\n\n[Truncated at {max_chars} characters]"
        return text

    snap_path = snapshots_dir() / f"{entry.slug}.md"
    if snap_path.is_file():
        return (
            f"[Local repo unavailable; returning synced snapshot for {entry.slug}]\n\n"
            + snap_path.read_text(encoding="utf-8", errors="replace")[:max_chars]
        )

    raise FileNotFoundError(
        f"No local repo or snapshot available for product {entry.slug!r}."
    )


def search_product_files(
    entry: ProductEntry, query: str, max_matches: int = 25
) -> list[dict[str, Any]]:
    """Case-insensitive substring search across non-sensitive text files in the product repo."""
    if not query.strip():
        raise ValueError("Search query cannot be empty.")
    needle = query.strip().lower()
    matches: list[dict[str, Any]] = []

    local_root = resolve_product_local_path(entry)
    if local_root and local_root.is_dir():
        for fpath in _iter_safe_files(local_root, max_files=500):
            if fpath.suffix.lower() not in TEXT_EXTENSIONS and fpath.name not in {
                "README",
                "CHANGELOG",
                "Dockerfile",
                "Makefile",
            }:
                continue
            try:
                if fpath.stat().st_size > MAX_FILE_BYTES:
                    continue
                raw = fpath.read_bytes()
                if _is_binary_bytes(raw[:1024]):
                    continue
                text = raw.decode("utf-8", errors="replace")
            except OSError:
                continue

            rel = str(fpath.relative_to(local_root))
            for idx, line in enumerate(text.splitlines(), start=1):
                if needle in line.lower():
                    matches.append(
                        {
                            "file": rel,
                            "line": idx,
                            "snippet": line.strip()[:240],
                        }
                    )
                    if len(matches) >= max_matches:
                        return matches
        return matches

    snap_path = snapshots_dir() / f"{entry.slug}.md"
    if snap_path.is_file():
        text = snap_path.read_text(encoding="utf-8", errors="replace")
        for idx, line in enumerate(text.splitlines(), start=1):
            if needle in line.lower():
                matches.append(
                    {
                        "file": f"product_snapshots/{entry.slug}.md",
                        "line": idx,
                        "snippet": line.strip()[:240],
                    }
                )
                if len(matches) >= max_matches:
                    break
        return matches

    raise FileNotFoundError(
        f"No local repo or snapshot available for product {entry.slug!r}."
    )


def sync_product_snapshot(entry: ProductEntry) -> Path:
    """Scan a local product and write `product_snapshots/<slug>.md` for cloud deploy."""
    local_root = resolve_product_local_path(entry)
    if not local_root or not local_root.is_dir():
        raise FileNotFoundError(
            f"Cannot sync {entry.slug!r}: local_path {entry.local_path!r} does not exist."
        )

    info = scan_product(entry)
    out_dir = snapshots_dir()
    out_dir.mkdir(parents=True, exist_ok=True)
    snap_path = out_dir / f"{entry.slug}.md"

    sections: list[str] = [
        f"# Product Snapshot: {entry.name} (`{entry.slug}`)",
        "",
        f"- **Stage:** {entry.stage or 'unspecified'}",
        f"- **URL:** {entry.url or 'unspecified'}",
        f"- **Tagline:** {entry.tagline or 'unspecified'}",
        f"- **Detected Stack:** {', '.join(info.get('detected_stack') or ['unknown'])}",
    ]
    if entry.notes:
        sections.extend(["", "## Notes", entry.notes])

    if info.get("manifests"):
        sections.extend(
            [
                "",
                "## Manifest Metadata",
                "```json",
                json.dumps(info["manifests"], indent=2),
                "```",
            ]
        )

    if info.get("doc_files"):
        sections.extend(["", "## Documentation Files"])
        sections.extend(f"- `{p}`" for p in info["doc_files"])

    if info.get("recent_commits"):
        sections.extend(["", "## Recent Commits"])
        sections.extend(f"- `{c}`" for c in info["recent_commits"])

    if info.get("readme_excerpt"):
        sections.extend(["", "## README Excerpt", info["readme_excerpt"]])

    # Include excerpts of up to 3 extra markdown docs (e.g. CHANGELOG, pricing)
    extra_docs = [
        d
        for d in info.get("doc_files", [])
        if not d.upper().startswith("README")
    ][:4]
    for rel_doc in extra_docs:
        try:
            doc_text = read_product_doc(entry, rel_doc, max_chars=2500)
            sections.extend(["", f"## Doc: `{rel_doc}`", doc_text])
        except Exception:
            continue

    snap_path.write_text("\n".join(sections).strip() + "\n", encoding="utf-8")
    return snap_path
