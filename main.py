"""Mistral Managed Agents entrypoint and interactive CLI for the GTM AI suite."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from mistralai import agents
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.status import Status
from rich.table import Table

from gtm_agent.agent import build_gtm_agent
from gtm_agent.config import (
    PROJECT_ROOT,
    ProductEntry,
    load_products,
    outputs_dir,
    save_products,
    validate_slug,
)
from gtm_agent.products import product_availability, sync_product_snapshot
from gtm_agent.tools.output_tools import _write_sync as _write_output_sync

load_dotenv(PROJECT_ROOT / ".env", override=False)

# Exported for `agents info`, `agents serve`, and `agents deploy` (main:agent)
agent = build_gtm_agent()

console = Console()


def _cmd_list_products() -> int:
    entries = load_products()
    if not entries:
        console.print(
            "[yellow]No products registered.[/yellow] Add one with:\n"
            "  uv run python main.py add-product <slug> <local_path>"
        )
        return 0

    table = Table(title="Registered Software Products")
    table.add_column("Slug", style="cyan", no_wrap=True)
    table.add_column("Name", style="bold")
    table.add_column("Stage", style="magenta")
    table.add_column("Availability", style="green")
    table.add_column("Local Path")
    table.add_column("URL")

    for e in entries:
        avail = product_availability(e)
        avail_style = {
            "local": "[green]local[/green]",
            "snapshot": "[yellow]snapshot[/yellow]",
            "missing": "[red]missing[/red]",
        }[avail]
        table.add_row(
            e.slug,
            e.name,
            e.stage or "-",
            avail_style,
            e.local_path or "-",
            e.url or "-",
        )
    console.print(table)
    return 0


def _cmd_add_product(args: argparse.Namespace) -> int:
    try:
        slug = validate_slug(args.slug)
    except ValueError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        return 1

    repo_path = Path(args.local_path).expanduser().resolve()
    if not repo_path.is_dir():
        console.print(f"[red]Error:[/red] Directory does not exist: {repo_path}")
        return 1

    entries = load_products()
    new_entry = ProductEntry(
        slug=slug,
        name=args.name or slug,
        local_path=str(repo_path),
        url=args.url,
        tagline=args.tagline,
        stage=args.stage,
        notes=args.notes,
    )

    updated = False
    for idx, existing in enumerate(entries):
        if existing.slug.lower() == slug:
            new_entry.compliance_rules = existing.compliance_rules
            new_entry.docs_globs = existing.docs_globs
            entries[idx] = new_entry
            updated = True
            break
    if not updated:
        entries.append(new_entry)

    saved_to = save_products(entries)
    verb = "Updated" if updated else "Added"
    console.print(f"[green]{verb}[/green] product [cyan]{slug}[/cyan] in {saved_to}")
    return 0


def _cmd_sync_products(slug: str | None) -> int:
    entries = load_products()
    if slug:
        target = slug.strip().lower()
        entries = [e for e in entries if e.slug.lower() == target]
        if not entries:
            console.print(f"[red]Error:[/red] Unknown product slug {slug!r}")
            return 1

    if not entries:
        console.print("[yellow]No products to sync.[/yellow]")
        return 0

    exit_code = 0
    for e in entries:
        try:
            snap = sync_product_snapshot(e)
            console.print(f"[green]Synced[/green] {e.slug} -> {snap}")
        except FileNotFoundError as exc:
            console.print(f"[red]Skipped[/red] {e.slug}: {exc}")
            exit_code = 1
    return exit_code


def _require_api_key() -> bool:
    if os.environ.get("MISTRAL_API_KEY", "").strip():
        return True
    console.print(
        Panel(
            "MISTRAL_API_KEY is not set.\n"
            "Copy `.env.example` to `.env` and add your key from https://console.mistral.ai/",
            title="Missing API Key",
            border_style="red",
        )
    )
    return False


def _prompt_human_approval(callback: agents.OpenApproval) -> agents.AllowApproval | agents.DenyApproval:
    req = callback.request
    title = callback.title or req.title or req.tool.id
    formatted_input = json.dumps(req.input, indent=2, ensure_ascii=False)
    console.print(
        Panel(
            f"[bold]Tool:[/bold] {req.tool.id}\n"
            f"[bold]Title:[/bold] {title}\n"
            f"[bold]Arguments:[/bold]\n{formatted_input}",
            title="Human Approval Required",
            border_style="yellow",
        )
    )
    while True:
        choice = input("Approve this action? [a]llow / [d]eny: ").strip().lower()
        if choice in {"a", "allow", "y", "yes"}:
            return agents.AllowApproval()
        if choice in {"d", "deny", "n", "no"}:
            return agents.DenyApproval()
        console.print("[dim]Please enter 'a' to allow or 'd' to deny.[/dim]")


async def _drive_turn(
    session: agents.Session, prompt: str, status: Status | None = None
) -> agents.TurnState:
    state = await session.run(prompt)
    while isinstance(state, agents.Blocked):
        turn = session.turn(state.turn_id)
        for callback in state.callbacks:
            if isinstance(callback, agents.OpenApproval):
                # Stop the Rich spinner so it cannot redraw over the blocking input() prompt.
                if status is not None:
                    status.stop()
                try:
                    decision = _prompt_human_approval(callback)
                finally:
                    if status is not None:
                        status.start()
                await turn.answer(callback.id, decision)
            else:
                console.print(
                    f"[yellow]Unhandled callback {type(callback).__name__}: {callback.id}[/yellow]"
                )
        state = await turn.result(after=state)
    return state


def _print_turn_result(state: agents.TurnState) -> None:
    match state:
        case agents.Completed(text=text):
            console.print(Markdown(text or "_(No text output)_"))
        case agents.Failed(error=error):
            console.print(f"[red]Turn failed ({error.code}):[/red] {error.message}")
        case _:
            console.print(f"[yellow]Turn ended in state:[/yellow] {type(state).__name__}")


async def _run_once(prompt: str, product: str | None, strict_approvals: bool) -> int:
    if not _require_api_key():
        return 1
    run_agent = build_gtm_agent(auto_approve_local_writes=False) if strict_approvals else agent
    full_prompt = (
        f"[Focus product slug: {product}]\n\n{prompt}" if product else prompt
    )
    session = await run_agent.start_session()
    try:
        with console.status("[bold cyan]Running GTM orchestrator...[/bold cyan]") as status:
            state = await _drive_turn(session, full_prompt, status)
        _print_turn_result(state)
        return 0 if isinstance(state, agents.Completed) else 1
    finally:
        await session.cancel()


async def _run_chat(product: str | None, strict_approvals: bool) -> int:
    if not _require_api_key():
        return 1
    run_agent = build_gtm_agent(auto_approve_local_writes=False) if strict_approvals else agent
    session = await run_agent.start_session()
    console.print(
        Panel(
            "GTM Orchestrator interactive session.\n"
            "Commands: `/products`, `/outputs`, `/exit`",
            title="Mistral GTM Agent",
            border_style="cyan",
        )
    )
    try:
        while True:
            try:
                user_input = input("\nyou> ").strip()
            except (EOFError, KeyboardInterrupt):
                console.print("\n[dim]Exiting session.[/dim]")
                break

            if not user_input:
                continue
            if user_input in {"/exit", "/quit"}:
                break
            if user_input == "/products":
                _cmd_list_products()
                continue
            if user_input == "/outputs":
                base = outputs_dir()
                files = (
                    sorted(str(p.relative_to(base)) for p in base.rglob("*") if p.is_file())
                    if base.exists()
                    else []
                )
                console.print(files or "[dim]No outputs saved yet.[/dim]")
                continue

            prompt = (
                f"[Focus product slug: {product}]\n\n{user_input}"
                if product
                else user_input
            )
            state = await _drive_turn(session, prompt)
            console.print()
            _print_turn_result(state)
    finally:
        await session.cancel()
    return 0


async def _pull_session_outputs(session_id: str) -> int:
    if not _require_api_key():
        return 1
    deployed = agents.Agent.load_from(agent_name="gtm-orchestrator")
    sess = deployed.session(session_id)
    children = await sess.subagents()

    # iter_events() streams live; stop a session's stream once it has been idle for
    # GTM_PULL_IDLE_SECONDS (default 15s), which is generous for already-finished sessions.
    idle_timeout = float(os.environ.get("GTM_PULL_IDLE_SECONDS", "15"))
    extracted: dict[tuple[str, str], str] = {}
    for s in [sess, *children]:
        it = s.iter_events().__aiter__()
        while True:
            try:
                ev = await asyncio.wait_for(it.__anext__(), timeout=idle_timeout)
            except StopAsyncIteration:
                break
            except asyncio.TimeoutError:
                console.print(
                    f"[dim]No new events for {idle_timeout:.0f}s from {s.id}; moving on.[/dim]"
                )
                break
            entry = getattr(ev, "entry", ev)
            name = getattr(entry, "tool_name", None) or getattr(entry, "name", None)
            if name and "write_gtm_output" in str(name):
                args = getattr(entry, "arguments", None) or getattr(entry, "input", None) or {}
                if isinstance(args, dict) and args.get("product_slug") and args.get("filename"):
                    extracted[(str(args["product_slug"]), str(args["filename"]))] = str(
                        args.get("content", "")
                    )

    if not extracted:
        console.print(f"[yellow]No write_gtm_output files found in session {session_id}.[/yellow]")
        return 0

    base = outputs_dir()
    table = Table(title=f"Exported Outputs from Session {session_id}")
    table.add_column("Product", style="cyan")
    table.add_column("File", style="bold")
    table.add_column("Bytes", justify="right", style="green")
    table.add_column("Mac Path")

    for (raw_slug, filename), content in sorted(extracted.items()):
        try:
            result = _write_output_sync(raw_slug, filename, content)
        except ValueError as exc:
            console.print(f"[red]Skipped[/red] {raw_slug}/{filename}: {exc}")
            continue
        table.add_row(raw_slug, filename, str(result["bytes_written"]), result["absolute_path"])

    console.print(table)
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gtm-agent",
        description="Multi-agent Go-To-Market AI system powered by Mistral Managed Agents.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list-products", help="List registered software products.")

    add_p = sub.add_parser("add-product", help="Register or update a local software product.")
    add_p.add_argument("slug", help="Short lowercase identifier (e.g. my-saas)")
    add_p.add_argument("local_path", help="Path to local codebase or docs directory")
    add_p.add_argument("--name", help="Display name of the product")
    add_p.add_argument("--url", help="Public website or app URL")
    add_p.add_argument("--tagline", help="One-line product description")
    add_p.add_argument("--stage", help="Launch stage (e.g. beta, ga, pre-launch)")
    add_p.add_argument("--notes", help="Additional GTM context")

    sync_p = sub.add_parser(
        "sync-products",
        help="Scan local product repos and write product_snapshots/<slug>.md for Studio deploy.",
    )
    sync_p.add_argument("slug", nargs="?", help="Optional product slug to sync")

    pull_p = sub.add_parser(
        "pull-outputs",
        help="Export write_gtm_output files from a Mistral Studio session to your Mac.",
    )
    pull_p.add_argument("session_id", help="Mistral Studio session UUID")

    chat_p = sub.add_parser("chat", help="Start an interactive multi-turn GTM chat session.")
    chat_p.add_argument("--product", help="Default product slug for this session")
    chat_p.add_argument(
        "--strict-approvals",
        action="store_true",
        help="Require human approval for local file writes under outputs/ too.",
    )

    run_p = sub.add_parser("run", help="Run a single GTM prompt and exit.")
    run_p.add_argument("prompt", help="Task prompt for the GTM orchestrator")
    run_p.add_argument("--product", help="Target product slug")
    run_p.add_argument(
        "--strict-approvals",
        action="store_true",
        help="Require human approval for local file writes under outputs/ too.",
    )

    return parser


def main() -> int:
    load_dotenv()
    parser = _build_parser()
    args = parser.parse_args()

    if args.command == "list-products":
        return _cmd_list_products()
    if args.command == "add-product":
        return _cmd_add_product(args)
    if args.command == "sync-products":
        return _cmd_sync_products(args.slug)
    if args.command == "pull-outputs":
        return asyncio.run(_pull_session_outputs(args.session_id))
    if args.command == "chat":
        return asyncio.run(_run_chat(args.product, args.strict_approvals))
    if args.command == "run":
        return asyncio.run(_run_once(args.prompt, args.product, args.strict_approvals))
    return 1


if __name__ == "__main__":
    sys.exit(main())
