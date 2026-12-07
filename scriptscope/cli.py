"""Terminal interface for ScriptScope."""
from __future__ import annotations

import argparse
import sys

from rich import box
from rich.columns import Columns
from rich.console import Console
from rich.console import Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .mutate import break_preset, divergence
from .parser import disassemble, parse_asm, parse_hex
from .presets import all_presets
from .vm import Context, Result, Step, run


console = Console()


def _parse_script(value: str):
    try:
        return parse_hex(value)
    except ValueError:
        return parse_asm(value)


def _short(value: bytes) -> str:
    if len(value) > 8:
        return f"{value[:2].hex()}…{value[-2:].hex()} ({len(value)}B)"
    return value.hex() or "<empty>"


def _show_step(step: Step, scripts: tuple, interactive: bool = False) -> str:
    stack = Table(title="Main stack", box=box.SIMPLE)
    stack.add_column("#", justify="right")
    stack.add_column("Value")
    for index, item in enumerate(step.stack_after):
        stack.add_row(str(index), Text(_short(item), style="bold green" if index == len(step.stack_after) - 1 else ""))
    alt = "\n".join(_short(x) for x in step.altstack) or "(empty)"
    script_rows = []
    for label, ops in zip(("scriptSig", "scriptPubKey"), scripts):
        current = step.index if label == step.which_script else -1
        rendered = []
        for i, op in enumerate(ops):
            token = disassemble([op])
            if i == current: rendered.append(f"[bold yellow]> {token}[/bold yellow]")
            elif step.skipped and label == step.which_script and i <= current: rendered.append(f"[dim]{token}[/dim]")
            else: rendered.append(token)
        script_rows.append(Panel(" ".join(rendered), title=label))
    detail = Group(stack, f"Altstack: {alt}", f"\n{step.explanation}" + (f"\n[red]{step.error}[/red]" if step.error else ""))
    console.print(Panel(Columns([Group(*script_rows), detail], expand=True), title="ScriptScope"))
    if interactive:
        answer = input("Enter = next, r = run, q = quit: ").strip().lower()
        return "quit" if answer == "q" else "run" if answer == "r" else "next"
    return "next"


def _trace(result: Result, scripts: tuple, step_mode: bool = False) -> None:
    stepping = step_mode
    for step in result.steps:
        action = _show_step(step, scripts, stepping)
        if action == "quit":
            return
        if action == "run":
            stepping = False
    style = "green" if result.ok else "red"
    verdict = "PASS" if result.ok else "FAIL"
    console.print(Panel(f"[bold {style}]{verdict}[/bold {style}] — {result.reason}", border_style=style))


def _run_command(args: argparse.Namespace) -> int:
    result = run(_parse_script(args.sig), _parse_script(args.pubkey),
                 Context(bytes.fromhex(args.sighash) if args.sighash else bytes(32), args.locktime, args.sequence))
    _trace(result, (_parse_script(args.sig), _parse_script(args.pubkey)), args.step)
    return 0 if result.ok else 1


def _preset_command(args: argparse.Namespace) -> int:
    presets = all_presets()
    if args.preset_action == "list":
        for preset in presets.values():
            console.print(f"[bold]{preset.name}[/bold] — {preset.description}")
        return 0
    if args.name not in presets:
        console.print(f"Unknown preset: {args.name}", style="red")
        return 2
    preset = presets[args.name]
    result = run(preset.script_sig, preset.script_pubkey, preset.ctx)
    if args.break_run:
        broken, change = break_preset(preset, args.seed)
        bad = run(broken.script_sig, broken.script_pubkey, broken.ctx)
        index = divergence(result.steps, bad.steps)
        console.print(f"Mutation: {change}; first divergence: step {index}")
        if index is not None and index < len(result.steps) and index < len(bad.steps):
            good_step, bad_step = result.steps[index], bad.steps[index]
            console.print(f"Valid stack: {[ _short(x) for x in good_step.stack_after ]}")
            console.print(f"Broken stack: {[ _short(x) for x in bad_step.stack_after ]}")
            if bad_step.error:
                console.print(f"Failure: {bad_step.error}", style="red")
        _trace(bad, (broken.script_sig, broken.script_pubkey), args.step)
        return 0 if not bad.ok else 1
    _trace(result, (preset.script_sig, preset.script_pubkey), args.step)
    return 0 if result.ok else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="scriptscope")
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run", help="execute two scripts")
    run_parser.add_argument("--sig", required=True); run_parser.add_argument("--pubkey", required=True)
    run_parser.add_argument("--sighash"); run_parser.add_argument("--locktime", type=int, default=0)
    run_parser.add_argument("--sequence", type=int, default=0xffffffff)
    run_parser.add_argument("--step", action="store_true"); run_parser.add_argument("--trace", action="store_true")
    run_parser.set_defaults(func=_run_command)
    dis = sub.add_parser("disasm"); dis.add_argument("hex"); dis.set_defaults(func=lambda a: (console.print(disassemble(parse_hex(a.hex))) or 0))
    preset = sub.add_parser("preset"); actions = preset.add_subparsers(dest="preset_action", required=True)
    actions.add_parser("list").set_defaults(func=_preset_command)
    prun = actions.add_parser("run"); prun.add_argument("name"); prun.add_argument("--step", action="store_true")
    prun.add_argument("--trace", action="store_true"); prun.add_argument("--break", dest="break_run", action="store_true")
    prun.add_argument("--seed", type=int, default=1); prun.set_defaults(func=_preset_command)
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (ValueError, RuntimeError) as exc:
        console.print(f"Error: {exc}", style="red")
        return 2


if __name__ == "__main__":
    sys.exit(main())
