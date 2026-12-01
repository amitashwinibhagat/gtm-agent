"""Safe local codebase scanner, reader, searcher, and snapshot generator."""

from __future__ import annotations

import fnmatch
import json
import os
import re
import subprocess
import tomllib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from gtm_agent.config import (
    ProductEntry,
    atomic_write_bytes,
    resolve_confined_path,
    resolve_product_local_path,
    snapshots_dir,
)

IGNORED_DIRS = {
    "node_modules",
    "venv",
    "dist",
    "build",
    "target",
    "__pycache__",
    "Pods",
    "DerivedData",
    "vendor",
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
    "*.p8",
    "*.p12",
    "*.pfx",
    "*.jks",
    "*.keystore",
    "*.mobileprovision",
    ".npmrc",
    ".pypirc",
    ".netrc",
    "*secret*",
    "*token*",
    "*credential*",
    "id_rsa*",
    "id_ed25519*",
    "*.sqlite",
    "*.sqlite3",
    "*.db",
    "service-account*.json",
    "*serviceaccount*.json",
)

# Internal ops / agent runbooks: never shipped into snapshots or LLM prompts.
OPS_DOC_PATTERNS = (
    "agents.md",
    "claude.md",
    "gemini.md",
    "*deploy*",
    "*runbook*",
    "*gcp_setup*",
    "*infra*",
    "ops*",
    "*-ops*",
    "*_ops*",
    "*notar*",
    "*security*",
    "*audit*",
    "*pentest*",
    "*incident*",
    "*postmortem*",
    "*_setup*",
    "*-setup*",
    "*signing*",
    "third_party_licenses*",
    "licenses*",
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
    ".swift",
}

MAX_FILE_BYTES = 512 * 1024
SCAN_SNAPSHOT_SUMMARY_CHARS = 2000
SNAPSHOT_DOC_CHARS = 2500

# --- Redaction -----------------------------------------------------------------

_REDACTIONS: list[tuple[re.Pattern[str], str]] = [
    # SSH / scp style user@host
    (re.compile(r"\b[\w.-]+@(\d{1,3}(?:\.\d{1,3}){3})\b"), "[REDACTED_USER@HOST]"),
    # IPv4 addresses
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?:/\d{1,2})?\b"), "[REDACTED_IP]"),
    # UUIDs (issuer IDs, tenant IDs, ...)
    (
        re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"),
        "[REDACTED_UUID]",
    ),
    # Apple / App Store Connect key files and key ids
    (re.compile(r"AuthKey_[A-Z0-9]{8,12}\.p8"), "AuthKey_[REDACTED].p8"),
    (
        re.compile(r"(?i)(api[-_ ]?key(?:[-_ ]?id)?|key id|issuer|team id|api-issuer)([\"'`:= ]+)([A-Za-z0-9-]{8,})"),
        r"\1\2[REDACTED]",
    ),
    # Apple Developer team ids in parentheses, e.g. "LLP ([REDACTED_TEAM_ID])"
    (re.compile(r"\(([A-Z0-9]{10})\)"), "([REDACTED_TEAM_ID])"),
    # Common secret-looking tokens
    (
        re.compile(
            r"\b(?:(?:sk|pk|rk)[-_](?:live_|test_|proj-|ant-)?[A-Za-z0-9_-]{20,}"
            r"|gh[pousr]_[A-Za-z0-9]{30,}|xox[abp]-[A-Za-z0-9-]{10,}"
            r"|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35})\b"
        ),
        "[REDACTED_TOKEN]",
    ),
    (re.compile(r"(?i)\b(bearer)\s+[A-Za-z0-9._-]{16,}"), r"\1 [REDACTED_TOKEN]"),
    (
        re.compile(r"(?i)\b([A-Z0-9_]*(?:SECRET|TOKEN|PASSWORD|API_KEY)[A-Z0-9_]*)\s*=\s*\S+"),
        r"\1=[REDACTED]",
    ),
    # Private key blocks
    (
        re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S),
        "[REDACTED_PRIVATE_KEY]",
    ),
    # Personal email addresses (public support@product addresses are kept)
    (
        re.compile(
            r"(?i)\b[\w.+-]+@(?:gmail|googlemail|yahoo|ymail|outlook|hotmail|live|icloud|me|mac|proton|protonmail|aol)\.[\w.]+\b"
        ),
        "[REDACTED_EMAIL]",
    ),
    # Absolute home paths
    (re.compile(r"/Users/[^/\s]+/"), "~/"),
    (re.compile(r"/home/[^/\s]+/"), "~/"),
]

# Lines that describe live infra access are dropped entirely.
_DROP_LINE_RE = re.compile(
    r"(?i)(\bssh\s+\S+@|\bscp\s|gcloud\s+compute\s+ssh|notarytool\s+store-credentials|--api-key\b|--api-issuer\b|mysql\s+-[A-Za-z])"
)


def redact_sensitive_text(text: str) -> str:
    """Strip infrastructure secrets, IPs, key ids, emails and home paths from text."""
    kept = [line for line in text.splitlines() if not _DROP_LINE_RE.search(line)]
    out = "\n".join(kept)
    for pattern, repl in _REDACTIONS:
        out = pattern.sub(repl, out)
    return out


# --- File walking --------------------------------------------------------------


def is_sensitive_filename(path: Path) -> bool:
    """Return True if a filename matches sensitive/secret patterns."""
    name = path.name.lower()
    return any(fnmatch.fnmatch(name, pat) for pat in SENSITIVE_PATTERNS)


def is_ops_doc(rel_path: str) -> bool:
    """Return True for internal ops/agent runbooks that must never leave the machine."""
    name = Path(rel_path).name.lower()
    return any(fnmatch.fnmatch(name, pat) for pat in OPS_DOC_PATTERNS)


def _is_binary_bytes(sample: bytes) -> bool:
    return b"\x00" in sample


def _is_within(root: Path, candidate: Path) -> bool:
    try:
        candidate.resolve().relative_to(root.resolve())
        return True
    except (ValueError, OSError):
        return False


def _iter_safe_files(root: Path, max_files: int = 400) -> list[Path]:
    """Walk `root`, skipping hidden dirs, build/vendor dirs, secrets, and symlink escapes."""
    collected: list[Path] = []
    root_resolved = root.resolve()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(
            d for d in dirnames if d not in IGNORED_DIRS and not d.startswith(".")
        )
        for fname in sorted(filenames):
            if fname in IGNORED_LOCKFILES or fname.startswith("."):
                continue
            fpath = Path(dirpath) / fname
            if is_sensitive_filename(fpath):
                continue
            if fpath.is_symlink() and not _is_within(root_resolved, fpath):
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
    if (root / "Package.swift").is_file() or any(root.glob("*.xcodeproj")):
        stack.append("Swift")
    if (root / "Dockerfile").is_file():
        stack.append("Docker")

    return stack, meta


def _git(root: Path, *args: str) -> str | None:
    if not (root / ".git").exists():
        return None
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if proc.returncode == 0:
            return proc.stdout
    except Exception:
        pass
    return None


def _recent_git_commits(root: Path, limit: int = 10) -> list[str]:
    """Return recent git commit subjects if `root` is a git repo."""
    out = _git(root, "log", f"-n{limit}", "--oneline")
    if not out:
        return []
    return [line.strip() for line in out.splitlines() if line.strip()]


def _git_head_sha(root: Path) -> str | None:
    out = _git(root, "rev-parse", "HEAD")
    return out.strip() if out else None


def product_availability(entry: ProductEntry) -> str:
    """Return 'local', 'snapshot', or 'missing'."""
    local_root = resolve_product_local_path(entry)
    if local_root and local_root.is_dir():
        return "local"
    snap = snapshots_dir() / f"{entry.slug}.md"
    if snap.is_file():
        return "snapshot"
    return "missing"


def _select_docs(entry: ProductEntry, rel_files: list[str], limit: int = 4) -> list[str]:
    """Pick extra docs to embed in a snapshot, ordered by `entry.docs_globs` priority."""
    candidates = [
        rf
        for rf in rel_files
        if rf.lower().endswith((".md", ".mdx", ".rst", ".txt"))
        and not Path(rf).name.upper().startswith("README")
        and not is_ops_doc(rf)
    ]
    chosen: list[str] = []
    for glob in entry.docs_globs:
        if glob.upper().startswith("README"):
            continue
        for rf in candidates:
            if rf in chosen:
                continue
            name_match = fnmatch.fnmatch(Path(rf).name.lower(), glob.lower())
            path_match = fnmatch.fnmatch(rf.lower(), glob.lower())
            # "*.md" only matches top-level files; "docs/**/*.md" matches nested.
            if glob.startswith("*") and "/" not in glob and "/" in rf:
                path_match = False
                name_match = False
            if name_match or path_match:
                chosen.append(rf)
                if len(chosen) >= limit:
                    return chosen
    return chosen


# --- Snapshot section helpers ----------------------------------------------------

_SECTION_RE = re.compile(r"^## (.+)$", re.M)


def _snapshot_sections(text: str) -> list[tuple[str, str]]:
    """Split a snapshot into (heading, body) pairs on `## ` headings."""
    matches = list(_SECTION_RE.finditer(text))
    sections: list[tuple[str, str]] = []
    if matches and matches[0].start() > 0:
        sections.append(("Overview", text[: matches[0].start()].strip()))
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        sections.append((m.group(1).strip(), text[m.start() : end].strip()))
    return sections


def _section_key(heading: str) -> str:
    m = re.search(r"`([^`]+)`", heading)
    return (m.group(1) if m else heading).strip().lower()


def scan_product(entry: ProductEntry) -> dict[str, Any]:
    """Scan a product's local codebase or fall back to its synced snapshot."""
    local_root = resolve_product_local_path(entry)
    snap_path = snapshots_dir() / f"{entry.slug}.md"
    base: dict[str, Any] = {
        "slug": entry.slug,
        "name": entry.name,
        "url": entry.url,
        "tagline": entry.tagline,
        "stage": entry.stage,
        "notes": entry.notes,
        "compliance_rules": entry.compliance_rules,
    }

    if local_root and local_root.is_dir():
        files = _iter_safe_files(local_root, max_files=400)
        rel_files = [str(f.relative_to(local_root)) for f in files]
        top_level = sorted(
            p.name
            for p in local_root.iterdir()
            if p.name not in IGNORED_DIRS
            and not p.name.startswith(".")
            and not is_sensitive_filename(p)
        )
        doc_files = [
            rf
            for rf in rel_files
            if (rf.lower().endswith((".md", ".mdx", ".rst", ".txt")) or rf.lower().startswith("docs/"))
            and not is_ops_doc(rf)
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

        return base | {
            "source": "local",
            "local_path": str(local_root),
            "git_head_sha": _git_head_sha(local_root),
            "detected_stack": stack,
            "manifests": manifest_meta,
            "top_level_entries": top_level[:40],
            "doc_files": doc_files[:50],
            "selected_docs": _select_docs(entry, rel_files),
            "sample_files": rel_files[:80],
            "total_scanned_files": len(rel_files),
            "recent_commits": commits,
            "readme_excerpt": readme_excerpt,
        }

    if snap_path.is_file():
        text = snap_path.read_text(encoding="utf-8", errors="replace")
        sections = _snapshot_sections(text)
        sha_match = re.search(r"Source Git SHA:\*\* `?([0-9a-f]{7,40})", text)
        synced_match = re.search(r"Synced At:\*\* (\S+)", text)
        return base | {
            "source": "snapshot",
            "snapshot_path": f"product_snapshots/{entry.slug}.md",
            "snapshot_chars": len(text),
            "snapshot_git_sha": sha_match.group(1) if sha_match else None,
            "snapshot_synced_at": synced_match.group(1) if synced_match else None,
            "snapshot_summary": text[:SCAN_SNAPSHOT_SUMMARY_CHARS]
            + ("\n\n[Summary truncated]" if len(text) > SCAN_SNAPSHOT_SUMMARY_CHARS else ""),
            "snapshot_sections": [
                {"section": _section_key(h), "chars": len(b)} for h, b in sections
            ],
            "hint": (
                "Use read_product_file with relative_path set to a section name "
                "(e.g. 'README Excerpt' or a doc path like 'CHANGELOG.md') to read that section, "
                "and start_char to page through long content."
            ),
        }

    return base | {
        "source": "missing",
        "local_path": entry.local_path,
        "error": (
            f"Local path {entry.local_path!r} was not found and no snapshot exists at "
            f"product_snapshots/{entry.slug}.md. Update products.yaml or run "
            "`uv run python main.py sync-products`."
        ),
    }


def _page(text: str, start_char: int, max_chars: int) -> str:
    start = max(0, start_char)
    if start >= len(text) and text:
        return f"[start_char={start} is past the end of this content ({len(text)} chars). Nothing more to read.]"
    chunk = text[start : start + max_chars]
    end = start + len(chunk)
    if end < len(text):
        chunk += f"\n\n[Truncated: showing chars {start}-{end} of {len(text)}. Pass start_char={end} to continue.]"
    return chunk


def read_product_doc(
    entry: ProductEntry, relative_path: str, max_chars: int = 12000, start_char: int = 0
) -> str:
    """Safely read a non-sensitive text file from a product's repo or snapshot section."""
    local_root = resolve_product_local_path(entry)
    if local_root and local_root.is_dir():
        target = resolve_confined_path(local_root, relative_path)
        rel = str(target.relative_to(local_root.resolve()))
        if is_sensitive_filename(target) or any(
            part.startswith(".") for part in Path(rel).parts
        ):
            raise ValueError(f"Refusing to read sensitive or hidden file: {relative_path!r}")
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
        return _page(text, start_char, max_chars)

    snap_path = snapshots_dir() / f"{entry.slug}.md"
    if snap_path.is_file():
        text = snap_path.read_text(encoding="utf-8", errors="replace")
        sections = _snapshot_sections(text)
        wanted = relative_path.strip().lower().lstrip("./")
        body: str | None = None
        if wanted in {"", "*", "snapshot", "all", f"{entry.slug}.md", f"product_snapshots/{entry.slug}.md"}:
            body = text
        else:
            for heading, section_body in sections:
                key = _section_key(heading)
                if wanted in {key, heading.lower()} or Path(key).name == Path(wanted).name:
                    body = section_body
                    break
        if body is None:
            available = [_section_key(h) for h, _ in sections]
            raise FileNotFoundError(
                f"{relative_path!r} is not in the synced snapshot for {entry.slug} "
                f"(local repo unavailable). Available sections: {available}. "
                "Pass 'snapshot' to page through the whole snapshot."
            )
        return (
            f"[Local repo unavailable; returning snapshot section for {entry.slug}]\n\n"
            + _page(body, start_char, max_chars)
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
        root_resolved = local_root.resolve()
        for fpath in _iter_safe_files(local_root, max_files=500):
            if fpath.suffix.lower() not in TEXT_EXTENSIONS and fpath.name not in {
                "README",
                "CHANGELOG",
                "Dockerfile",
                "Makefile",
            }:
                continue
            rel = str(fpath.relative_to(local_root))
            if is_ops_doc(rel):
                continue
            try:
                resolved = resolve_confined_path(root_resolved, rel)
                if resolved.stat().st_size > MAX_FILE_BYTES:
                    continue
                raw = resolved.read_bytes()
                if _is_binary_bytes(raw[:1024]):
                    continue
                text = raw.decode("utf-8", errors="replace")
            except (OSError, ValueError):
                continue

            for idx, line in enumerate(text.splitlines(), start=1):
                if needle in line.lower():
                    matches.append(
                        {
                            "file": rel,
                            "line": idx,
                            "snippet": redact_sensitive_text(line.strip()[:240]),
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
    """Scan a local product and write a redacted `product_snapshots/<slug>.md` for cloud deploy."""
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
        f"- **Source Git SHA:** `{info.get('git_head_sha') or 'unknown'}`",
        f"- **Synced At:** {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
    ]
    if entry.notes:
        sections.extend(["", "## Notes", entry.notes])
    if entry.compliance_rules:
        sections.extend(["", "## Compliance Rules"])
        sections.extend(f"- {r}" for r in entry.compliance_rules)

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

    for rel_doc in info.get("selected_docs", []):
        try:
            full = read_product_doc(entry, rel_doc, max_chars=MAX_FILE_BYTES)
            doc_text = full[:SNAPSHOT_DOC_CHARS]
            if len(full) > SNAPSHOT_DOC_CHARS:
                doc_text += (
                    f"\n\n[Snapshot excerpt: first {SNAPSHOT_DOC_CHARS} of {len(full)} chars. "
                    "The rest is only readable when the local repo is available.]"
                )
            sections.extend(["", f"## Doc: `{rel_doc}`", doc_text])
        except Exception:
            continue

    content = redact_sensitive_text("\n".join(sections).strip()) + "\n"
    atomic_write_bytes(snap_path, content.encode("utf-8"))
    return snap_path
