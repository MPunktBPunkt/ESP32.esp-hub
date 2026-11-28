#!/usr/bin/env python3
"""Drift check for pack_ui wrappers vs canonical pack_ui_core.

Classifications:
  CORE_MATCH      — wrapper delegates to pack_ui_core (algorithm SoT)
  CORE_DRIFT      — wrapper still embeds a local gzip→PROGMEM copy
  PROJECT_CONFIG  — informational: ROOT/OUT/PAGES differ (never a core failure)
  UNKNOWN         — wrapper missing or unreadable
  SOURCE_UNAVAILABLE — pack_ui_core not resolvable
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

# Relative to ESP32.esp-hub repo root (this file's parents[1]).
# Analyzers live as sibling checkouts under ~/projects when present.
DEFAULT_WRAPPERS = [
    # esphub tree (relative paths resolved from hub root / workspace)
    "esp-hub-base/tools/pack_ui.py",
    "../esp32.wireguard/esp32.wireguard/tools/pack_ui.py",
    "../esp32.ergo/tools/pack_ui.py",
    "../nodes/esp32.rfmonitor/tools/pack_ui.py",
    "../nodes/esp32.heartrate/tools/pack_ui.py",
    "../nodes/esp32.ftmsprobe/tools/pack_ui.py",
    "../nodes/esp32.MeterMaster/tools/pack_ui.py",
    "../nodes/esp32.network/tools/pack_ui.py",
    "../nodes/esp32.io-control/tools/pack_ui.py",
    "../nodes/esp32.webradio/tools/pack_ui.py",
    "../nodes/esp32.communicator/tools/pack_ui.py",
]


def _hub_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _core_sha() -> str:
    core = Path(__file__).resolve().parent / "pack_ui_core.py"
    return hashlib.sha256(core.read_bytes()).hexdigest()


def _classify(text: str) -> str:
    if "pack_ui_core" in text and ("load_core_from_caller" in text or "import pack_ui_core" in text):
        return "CORE_MATCH"
    if "gzip.compress" in text and "PROGMEM" in text:
        return "CORE_DRIFT"
    return "UNKNOWN"


def _config_hint(text: str) -> str:
    bits: list[str] = []
    for m in re.finditer(r"^\s*(OUT|SRC|PAGES|ROOT)\s*=", text, re.M):
        bits.append(m.group(1))
    if "UiPagesGzEsp32" in text or "index_esp32_min" in text:
        bits.append("DUAL_OUT")
    return ",".join(dict.fromkeys(bits)) or "—"


def check_wrapper(path: Path, core_sha: str) -> tuple[str, str]:
    if not path.is_file():
        return "UNKNOWN", "missing"
    text = path.read_text(encoding="utf-8", errors="replace")
    klass = _classify(text)
    hint = _config_hint(text)
    extra = f"config={hint}"
    if klass == "CORE_MATCH":
        extra += f" core_sha={core_sha[:12]}"
    return klass, extra


def discover_extra(hub: Path) -> list[Path]:
    """Optional sibling analyzer / project wrappers."""
    projects = hub.parents[1] if hub.name == "ESP32.esp-hub" else hub.parent
    extras = [
        projects / "bt-analyzer" / "firmware" / "analyzer-node" / "tools" / "pack_ui.py",
        projects / "usb-analyzer" / "firmware" / "analyzer-node" / "tools" / "pack_ui.py",
    ]
    return [p for p in extras if p.is_file()]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="pack_ui core drift check")
    ap.add_argument("--wrapper", action="append", default=[], type=Path, help="Extra wrapper path")
    ap.add_argument("--strict", action="store_true", help="Exit 1 on any CORE_DRIFT/UNKNOWN")
    args = ap.parse_args(argv)

    hub = _hub_root()
    core = hub / "tools" / "pack_ui_core.py"
    if not core.is_file():
        print("SOURCE_UNAVAILABLE: pack_ui_core.py", file=sys.stderr)
        return 2

    core_sha = _core_sha()
    paths: list[Path] = []
    for rel in DEFAULT_WRAPPERS:
        paths.append((hub / rel).resolve())
    paths.extend(discover_extra(hub))
    paths.extend(p.resolve() for p in args.wrapper)

    # de-dupe
    seen: set[Path] = set()
    uniq: list[Path] = []
    for p in paths:
        if p not in seen:
            seen.add(p)
            uniq.append(p)

    print(f"pack_ui check — core {core_sha[:12]} @ {core}")
    print(f"{'status':<16} {'path'}")
    drift = 0
    unknown = 0
    match = 0
    for p in uniq:
        try:
            rel = p.relative_to(hub.parents[1]) if hub.parents[1] in p.parents else p
        except ValueError:
            rel = p
        klass, extra = check_wrapper(p, core_sha)
        print(f"{klass:<16} {rel}  ({extra})")
        if klass == "CORE_MATCH":
            match += 1
        elif klass == "CORE_DRIFT":
            drift += 1
        else:
            unknown += 1

    print(
        f"summary: CORE_MATCH={match} CORE_DRIFT={drift} UNKNOWN={unknown} "
        f"(PROJECT_CONFIG differences are not algorithm drift)"
    )
    if args.strict and (drift or unknown):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
