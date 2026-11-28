#!/usr/bin/env python3
"""Canonical gzip→PROGMEM packer for ESP32 family WebUI assets (stdlib only).

Project wrappers supply ROOT / pages / OUT only; the packing algorithm lives here.
Resolve this module via ESPHUB_HUB_ROOT or a sibling ESP32.esp-hub checkout.
"""
from __future__ import annotations

import argparse
import gzip
import os
import sys
from pathlib import Path


def resolve_hub_tools() -> Path:
    """Locate ESP32.esp-hub/tools containing this module."""
    env = os.environ.get("ESPHUB_HUB_ROOT", "").strip()
    if env:
        cand = Path(env).expanduser().resolve() / "tools"
        if (cand / "pack_ui_core.py").is_file():
            return cand
    # When imported as pack_ui_core from hub/tools:
    here = Path(__file__).resolve().parent
    if (here / "pack_ui_core.py").is_file() and here.name == "tools":
        return here
    # Walk from CWD and common parents looking for sibling hub.
    start = Path.cwd().resolve()
    for parent in [start, *start.parents]:
        cand = parent / "ESP32.esp-hub" / "tools"
        if (cand / "pack_ui_core.py").is_file():
            return cand
        if parent.name == "ESP32.esp-hub" and (parent / "tools" / "pack_ui_core.py").is_file():
            return parent / "tools"
    raise SystemExit(
        "SOURCE_UNAVAILABLE: pack_ui_core — set ESPHUB_HUB_ROOT to ESP32.esp-hub root"
    )


def load_core_from_caller(caller_file: str):
    """Import pack_ui_core for a project wrapper (tools/pack_ui.py)."""
    tools = None
    env = os.environ.get("ESPHUB_HUB_ROOT", "").strip()
    if env:
        cand = Path(env).expanduser().resolve() / "tools"
        if (cand / "pack_ui_core.py").is_file():
            tools = cand
    if tools is None:
        here = Path(caller_file).resolve()
        for parent in here.parents:
            cand = parent / "ESP32.esp-hub" / "tools"
            if (cand / "pack_ui_core.py").is_file():
                tools = cand
                break
            if parent.name == "ESP32.esp-hub" and (parent / "tools" / "pack_ui_core.py").is_file():
                tools = parent / "tools"
                break
    if tools is None:
        raise SystemExit(
            "SOURCE_UNAVAILABLE: pack_ui_core — set ESPHUB_HUB_ROOT to ESP32.esp-hub root"
        )
    sys.path.insert(0, str(tools))
    import pack_ui_core as core  # noqa: WPS433

    return core


def emit_array(arr_name: str, len_name: str, gz: bytes) -> list[str]:
    lines = [
        f"static const size_t {len_name} = {len(gz)};",
        f"static const uint8_t {arr_name}[] PROGMEM = {{",
    ]
    row: list[str] = []
    for b in gz:
        row.append(f"0x{b:02x}")
        if len(row) == 12:
            lines.append("  " + ", ".join(row) + ",")
            row = []
    if row:
        lines.append("  " + ", ".join(row) + ",")
    lines.append("};")
    lines.append("")
    return lines


def write_if_changed(out: Path, text: str) -> bool:
    """Write text if different. Returns True if file was written."""
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.is_file() and out.read_text(encoding="utf-8") == text:
        return False
    out.write_text(text, encoding="utf-8")
    return True


def render_single(
    *,
    raw: bytes,
    gz: bytes,
    source_label: str,
    arr: str = "PAGE_MAIN_GZ",
    ln: str = "PAGE_MAIN_GZ_LEN",
) -> str:
    lines = [
        "#pragma once",
        "",
        "#include <Arduino.h>",
        "",
        "/** Autogeneriert von tools/pack_ui.py — nicht von Hand editieren.",
        f" *  Quelle: {source_label} ({len(raw)} B) → gzip ({len(gz)} B).",
        " */",
    ]
    lines.extend(emit_array(arr, ln, gz)[:-1])  # drop trailing blank from emit_array
    lines.append("")
    return "\n".join(lines) + "\n"


def pack_single(
    *,
    src: Path,
    out: Path,
    source_label: str | None = None,
    arr: str = "PAGE_MAIN_GZ",
    ln: str = "PAGE_MAIN_GZ_LEN",
    unchanged_fmt: str = "default",
) -> int:
    """Pack one HTML file into one header. Returns process exit code."""
    if not src.is_file():
        print(f"pack_ui: fehlt {src}", file=sys.stderr)
        return 1
    raw = src.read_bytes()
    # mtime=0 → reproducible PROGMEM output (legacy copies used wall-clock mtime).
    gz = gzip.compress(raw, compresslevel=9, mtime=0)
    label = source_label if source_label is not None else f"web/{src.name}"
    text = render_single(raw=raw, gz=gz, source_label=label, arr=arr, ln=ln)
    changed = write_if_changed(out, text)
    if not changed:
        if unchanged_fmt == "out_name":
            print(f"pack_ui: {out.name} unveraendert ({len(raw)} → {len(gz)} B)")
        else:
            print(f"pack_ui: unveraendert ({len(raw)} → {len(gz)} B)")
        return 0
    print(f"pack_ui: {src.name} {len(raw)} B → {out.name} {len(gz)} B gzip")
    return 0


def pack_pages(
    *,
    root: Path,
    out: Path,
    pages: list[tuple[str, str, str]],
    web_subdir: str = "web",
) -> int:
    """Pack one or more web/*.html files into a single header.

    pages entries: (filename, ARR_NAME, LEN_NAME)
    Single-page lists use the historical single-file header comment style.
    """
    if len(pages) == 1:
        filename, arr, ln = pages[0]
        src = root / web_subdir / filename
        return pack_single(
            src=src,
            out=out,
            source_label=f"{web_subdir}/{filename}",
            arr=arr,
            ln=ln,
        )

    lines = [
        "#pragma once",
        "",
        "#include <Arduino.h>",
        "",
        "/** Autogeneriert von tools/pack_ui.py — nicht von Hand editieren. */",
        "",
    ]
    notes: list[str] = []
    for filename, arr, ln in pages:
        src = root / web_subdir / filename
        if not src.is_file():
            print(f"pack_ui: fehlt {src}", file=sys.stderr)
            return 1
        raw = src.read_bytes()
        gz = gzip.compress(raw, compresslevel=9, mtime=0)
        notes.append(f"{filename} {len(raw)}→{len(gz)}")
        lines.append(f"/* Quelle: {web_subdir}/{filename} ({len(raw)} B) → gzip ({len(gz)} B) */")
        lines.extend(emit_array(arr, ln, gz))
    text = "\n".join(lines) + "\n"
    if not write_if_changed(out, text):
        print("pack_ui: unveraendert (" + ", ".join(notes) + ")")
        return 0
    print("pack_ui: " + ", ".join(notes) + f" → {out.name}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Canonical pack_ui core")
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument(
        "--page",
        action="append",
        default=[],
        metavar="file:ARR:LEN",
        help="Repeatable. Default: index.html:PAGE_MAIN_GZ:PAGE_MAIN_GZ_LEN",
    )
    args = p.parse_args(argv)
    pages: list[tuple[str, str, str]] = []
    for spec in args.page:
        parts = spec.split(":")
        if len(parts) != 3:
            print(f"pack_ui: bad --page {spec}", file=sys.stderr)
            return 2
        pages.append((parts[0], parts[1], parts[2]))
    if not pages:
        pages = [("index.html", "PAGE_MAIN_GZ", "PAGE_MAIN_GZ_LEN")]
    return pack_pages(root=args.root.resolve(), out=args.out.resolve(), pages=pages)


if __name__ == "__main__":
    raise SystemExit(main())
