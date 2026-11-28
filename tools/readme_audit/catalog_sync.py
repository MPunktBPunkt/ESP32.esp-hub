#!/usr/bin/env python3
"""Hybrid project catalog sync (stdlib only).

Static metadata in catalog.json stays handwritten (class, layout, flags…).
Discoverable `version` / `version_source` / `version_candidates` are filled from
repo SoT (FW_VERSION / package.json / VERSION) via versions.py.

Optionally refreshes the family version table in ESP32.esp-hub/README.md between
<!-- FAMILY-CATALOG:BEGIN --> … <!-- FAMILY-CATALOG:END --> markers.

Usage:
  python3 tools/readme_audit/catalog_sync.py           # write
  python3 tools/readme_audit/catalog_sync.py --check   # exit 1 if would change
  python3 tools/readme_audit/catalog_sync.py --no-readme
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_TOOL_DIR = Path(__file__).resolve().parent
if str(_TOOL_DIR) not in sys.path:
    sys.path.insert(0, str(_TOOL_DIR))

from audit import hub_root, load_catalog, resolve_repo_path, resolve_workspace, tool_dir
from versions import discover_versions

FAMILY_BEGIN = "<!-- FAMILY-CATALOG:BEGIN -->"
FAMILY_END = "<!-- FAMILY-CATALOG:END -->"

# Short descriptions kept with the family table (handwritten); versions come from catalog.
FAMILY_BLURBS: dict[str, str] = {
    "ESP32.esp-hub": "Heartbeat, Lifecycle, BaseModule+UiTabs, gzip Web-UI, DiagLog, Recovery",
    "iobroker.esp-hub": "ioBroker-Adapter: Geräte, OTA, USB-Flash, Compiler, Monitor",
    "esp32.wireguard": "Modularer WireGuard-Client auf esp-hub-base; optional, nie blockierend",
    "esp32.network": "LAN-Scanner, Inventar, optional FritzBox TR-064",
    "esp32.io-control": "GPIO/ADC/DAC/PWM, I2C/SPI, Takt, DMM, Mini-Oszi",
    "esp32.communicator": "ESP-NOW Messenger, Anrufe, WebRTC-Signaling über Hub",
    "esp32.webradio": "Internet-Radio/Podcasts im Browser, radio-browser, Favoriten",
    "esp32.rfmonitor": "WLAN-/BLE-Beobachter, RF-Score, History, Hub-Telemetrie",
    "esp32.heartrate": "BLE-HF-Gateway (Polar H9), Sessions, Export, Hub",
    "esp32.ftmsprobe": "Fernsteuerbarer GATT/FTMS-Explorer (Ergo-Labor)",
    "esp32.MeterMaster": "OLED-Zähleranzeige für MeterMaster + optional Hub-Heartbeat",
    "hu-probe": "HU USB-Gadget-Messplattform (MSC/AOA) + Collector + WG",
    "esp32.bt-analyzer": "On-chip Bluetooth HCI analyzer (VHCI) + Lab-UI",
    "esp32.usb-analyzer": "USB Protocol Analyzer / Soft-MITM Lab (S3×2)",
    "esp32.bt-gateway": "WiFi→BT Classic A2DP/AVRCP Gateway (PDAP)",
    "esp32.pidrive": "USB-Medien-Gadget für PiDrive / Werksradio",
    "esp32.ergo": "Trainingsrechner / BLE-ERG für Hammer Varon XTR II",
}


def stable_catalog_json(catalog: dict[str, Any]) -> str:
    return json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"


def apply_versions(
    catalog: dict[str, Any], esphub: Path, projects: Path
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    snaps: list[dict[str, Any]] = []
    out = json.loads(json.dumps(catalog))  # deep copy
    # Stable metadata (no timestamp — keep catalog.json reproducible under --check)
    out["version_sync"] = {
        "tool": "tools/readme_audit/catalog_sync.py",
        "note": (
            "version / version_source / version_candidates are generated from repo SoT; "
            "all other repo fields are handwritten static metadata."
        ),
    }
    # Drop any previous generated_at if present
    out["version_sync"].pop("generated_at", None)
    for entry in out["repos"]:
        path = resolve_repo_path(entry, esphub, projects)
        if path is None:
            entry["version"] = None
            entry["version_source"] = None
            entry["version_candidates"] = []
            entry["version_status"] = "UNKNOWN"
            snaps.append(
                {
                    "id": entry["id"],
                    "error": "path not found",
                    "policy": entry.get("version_policy"),
                }
            )
            continue
        snap = discover_versions(entry, path)
        snaps.append(snap.to_dict())
        if snap.policy == "none":
            entry["version"] = None
            entry["version_source"] = None
            entry["version_candidates"] = []
            entry["version_status"] = "NOT_APPLICABLE"
            continue
        entry["version"] = snap.primary
        entry["version_source"] = snap.primary_source
        entry["version_candidates"] = snap.all_values
        entry["version_status"] = "OK" if snap.primary else "UNKNOWN"
    return out, snaps


def render_family_table(catalog: dict[str, Any]) -> str:
    lines = [
        "| Projekt | Klasse | Version | Kurzbeschreibung | Repo |",
        "|---------|--------|---------|------------------|------|",
    ]
    for entry in catalog["repos"]:
        rid = entry["id"]
        label = entry.get("class_label") or entry.get("class") or ""
        ver = entry.get("version")
        if entry.get("version_status") == "NOT_APPLICABLE" or ver is None:
            ver_s = "Planung"
        else:
            ver_s = str(ver)
        blurb = FAMILY_BLURBS.get(rid, "")
        gh = entry.get("github") or rid
        lines.append(
            f"| **{rid}** | {label} | {ver_s} | {blurb} | "
            f"[{rid}](https://github.com/MPunktBPunkt/{gh}) |"
        )
    return "\n".join(lines)


def sync_family_readme(readme_path: Path, catalog: dict[str, Any]) -> str | None:
    """Return new README text, or None if markers missing / unchanged handling."""
    text = readme_path.read_text(encoding="utf-8")
    table = render_family_table(catalog)
    block = f"{FAMILY_BEGIN}\n{table}\n{FAMILY_END}"
    if FAMILY_BEGIN in text and FAMILY_END in text:
        pattern = re.compile(
            re.escape(FAMILY_BEGIN) + r".*?" + re.escape(FAMILY_END),
            re.S,
        )
        new_text, n = pattern.subn(block, text, count=1)
        if n != 1:
            raise RuntimeError("family catalog markers found but replace failed")
        return new_text
    # Insert markers around the first project table that lists ESP32.esp-hub
    needle = "| Projekt | Klasse | Version | Kurzbeschreibung | Repo |"
    idx = text.find(needle)
    if idx < 0:
        raise RuntimeError("family version table not found in README.md")
    # Find end of table: next blank line after table rows starting with |
    end = idx
    lines = text[idx:].splitlines(keepends=True)
    consumed = 0
    for i, line in enumerate(lines):
        if i == 0 or line.startswith("|"):
            consumed += len(line)
            continue
        break
    end = idx + consumed
    new_text = text[:idx] + block + "\n" + text[end:]
    return new_text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sync generated version fields into catalog.json")
    parser.add_argument("--workspace", type=Path, default=None)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Do not write; exit 1 if catalog/README would change",
    )
    parser.add_argument(
        "--no-readme",
        action="store_true",
        help="Do not sync ESP32.esp-hub README family table",
    )
    parser.add_argument(
        "--dump-versions",
        type=Path,
        default=None,
        help="Write discovered version snapshots JSON (default: docs/readme-audit/versions.json)",
    )
    args = parser.parse_args(argv)

    catalog = load_catalog()
    esphub, projects = resolve_workspace(args.workspace)
    new_catalog, snaps = apply_versions(catalog, esphub, projects)

    catalog_path = tool_dir() / "catalog.json"
    old_catalog_text = catalog_path.read_text(encoding="utf-8")
    new_catalog_text = stable_catalog_json(new_catalog)
    catalog_changed = old_catalog_text != new_catalog_text

    readme_path = hub_root() / "README.md"
    readme_changed = False
    new_readme: str | None = None
    if not args.no_readme:
        new_readme = sync_family_readme(readme_path, new_catalog)
        readme_changed = new_readme != readme_path.read_text(encoding="utf-8")

    dump_path = args.dump_versions or (hub_root() / "docs" / "readme-audit" / "versions.json")
    dump_payload = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "repositories": snaps,
    }
    dump_text = json.dumps(dump_payload, indent=2, ensure_ascii=False) + "\n"
    dump_changed = True
    if dump_path.exists():
        # Ignore generated_at churn for --check by comparing repos only
        try:
            old = json.loads(dump_path.read_text(encoding="utf-8"))
            dump_changed = old.get("repositories") != snaps
        except json.JSONDecodeError:
            dump_changed = True

    if args.check:
        if catalog_changed or readme_changed:
            print("catalog_sync --check: CHANGES NEEDED", file=sys.stderr)
            if catalog_changed:
                print("  - catalog.json version fields stale", file=sys.stderr)
            if readme_changed:
                print("  - README.md family table stale", file=sys.stderr)
            print(
                "Run: python3 tools/readme_audit/catalog_sync.py",
                file=sys.stderr,
            )
            return 1
        print("catalog_sync --check: OK (catalog + family table in sync)")
        return 0

    if catalog_changed or args.check is False:
        catalog_path.write_text(new_catalog_text, encoding="utf-8")
        print(f"Wrote {catalog_path}")
    else:
        print(f"Unchanged {catalog_path}")

    if new_readme is not None and readme_changed:
        readme_path.write_text(new_readme, encoding="utf-8")
        print(f"Wrote {readme_path} family catalog table")
    elif not args.no_readme:
        print(f"Unchanged {readme_path} family catalog table")

    dump_path.parent.mkdir(parents=True, exist_ok=True)
    dump_path.write_text(dump_text, encoding="utf-8")
    print(f"Wrote {dump_path}")

    # Summary
    ok = sum(1 for e in new_catalog["repos"] if e.get("version_status") == "OK")
    na = sum(1 for e in new_catalog["repos"] if e.get("version_status") == "NOT_APPLICABLE")
    unk = sum(1 for e in new_catalog["repos"] if e.get("version_status") == "UNKNOWN")
    print(f"Versions: OK={ok} N/A={na} UNKNOWN={unk}")
    for e in new_catalog["repos"]:
        print(
            f"  {e['id']}: {e.get('version')}  "
            f"[{e.get('version_source') or e.get('version_status')}]"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
