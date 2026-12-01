"""Configuration, path confinement, and product catalog management."""

from __future__ import annotations

import os
import re
import tempfile
from pathlib import Path

import yaml
from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parent.parent

_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")


class ProductEntry(BaseModel):
    """A software product registered for GTM analysis and execution."""

    slug: str
    name: str
    local_path: str | None = None
    url: str | None = None
    tagline: str | None = None
    stage: str | None = None
    notes: str | None = None
    docs_globs: list[str] = Field(
        default_factory=lambda: [
            "README*",
            "CHANGELOG*",
            "*pricing*",
            "PRICING*",
            "docs/**/*.md",
            "*.md",
        ]
    )
    # Regulated-domain guardrails injected into every subagent's view of the product
    # (e.g. HIPAA for clinical tools, SEBI for investment tools, GST for tax tools).
    compliance_rules: list[str] = Field(default_factory=list)


def validate_slug(slug: str) -> str:
    """Validate and normalize a product slug for safe path construction."""
    cleaned = slug.strip().lower()
    if not _SLUG_RE.match(cleaned):
        raise ValueError(
            f"Invalid product slug {slug!r}. Use lowercase letters, digits, '-' or '_'."
        )
    return cleaned


def resolve_confined_path(base_dir: Path, relative_path: str) -> Path:
    """Resolve `relative_path` under `base_dir`, blocking traversal and symlink escapes."""
    if not relative_path or not relative_path.strip():
        raise ValueError("Path cannot be empty.")
    candidate_rel = Path(relative_path)
    if candidate_rel.is_absolute():
        raise ValueError(f"Absolute paths are not allowed: {relative_path!r}")
    base_resolved = base_dir.resolve()
    target_resolved = (base_resolved / candidate_rel).resolve()
    try:
        target_resolved.relative_to(base_resolved)
    except ValueError as exc:
        raise ValueError(
            f"Path escapes allowed directory: {relative_path!r}"
        ) from exc
    return target_resolved


# The deployed container has no .env, so this default is what Mistral Cloud runs.
DEFAULT_MODEL = "deepseek-v4-1-flash-1017"
_MODEL_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{1,127}$")


def get_model_name() -> str:
    """Return the configured Mistral model name (stable default; fail fast on garbage)."""
    model = os.environ.get("GTM_MODEL", "").strip() or DEFAULT_MODEL
    if not _MODEL_RE.match(model):
        raise ValueError(
            f"GTM_MODEL={model!r} is not a valid model identifier. "
            f"Unset it to use the default ({DEFAULT_MODEL})."
        )
    return model


def env_flag(name: str, default: bool = False) -> bool:
    """Parse a boolean environment flag (1/true/yes/on)."""
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def atomic_write_bytes(path: Path, data: bytes) -> None:
    """Write `data` to `path` atomically (temp file in same dir + os.replace)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def products_config_path() -> Path:
    """Return the resolved path to products.yaml."""
    raw = os.environ.get("GTM_PRODUCTS_CONFIG", "products.yaml").strip() or "products.yaml"
    p = Path(raw)
    return p if p.is_absolute() else (PROJECT_ROOT / p)


def snapshots_dir() -> Path:
    """Return the directory holding synced product Markdown snapshots."""
    return PROJECT_ROOT / "product_snapshots"


def outputs_dir() -> Path:
    """Return the directory where GTM deliverables are written."""
    raw = os.environ.get("GTM_OUTPUT_DIR", "outputs").strip() or "outputs"
    p = Path(raw).expanduser()
    return p if p.is_absolute() else (PROJECT_ROOT / p)


def resolve_product_local_path(entry: ProductEntry) -> Path | None:
    """Resolve `entry.local_path` relative to PROJECT_ROOT if needed."""
    if not entry.local_path:
        return None
    p = Path(entry.local_path).expanduser()
    if not p.is_absolute():
        p = PROJECT_ROOT / p
    return p.resolve()


def load_products(config_path: Path | None = None) -> list[ProductEntry]:
    """Load registered products from `products.yaml`."""
    path = config_path or products_config_path()
    if not path.exists():
        return []
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    items = raw.get("products", [])
    if not isinstance(items, list):
        raise ValueError(f"Expected 'products' list in {path}")
    return [ProductEntry.model_validate(item) for item in items]


def save_products(entries: list[ProductEntry], config_path: Path | None = None) -> Path:
    """Persist registered products to `products.yaml`."""
    path = config_path or products_config_path()
    payload = {
        "products": [
            {"slug": entry.slug, "name": entry.name}
            | entry.model_dump(exclude_none=True, exclude_defaults=True)
            for entry in entries
        ]
    }
    atomic_write_bytes(
        path, yaml.safe_dump(payload, sort_keys=False, allow_unicode=True).encode("utf-8")
    )
    return path


def get_product_by_slug(
    slug: str, config_path: Path | None = None
) -> ProductEntry | None:
    """Look up a product entry by slug (case-insensitive)."""
    target = slug.strip().lower()
    for entry in load_products(config_path):
        if entry.slug.lower() == target:
            return entry
    return None
