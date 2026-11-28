#!/usr/bin/env python3
"""Pinned esp-hub-base vendor sync for controlled consumers (stdlib only).

Consumers: analyzers, esp32.wireguard, classic Stage-A (HardwareInfo/CpuLoad), …
Manifests classify each vendor file; SoT remains ESP32.esp-hub/esp-hub-base.

Modes:
  check  — verify BASE_SYNC blobs match the pinned SoT revision
  sync   — restore only BASE_SYNC files from the pinned revision

Never writes INTENTIONAL_FORK, GENERATED, or UNKNOWN paths.
MISSING (BASE_SYNC absent) is reported by check; sync may recreate BASE_SYNC only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any


def die(msg: str, code: int = 2) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    raise SystemExit(code)


def load_manifest(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except OSError as e:
        die(f"cannot read manifest {path}: {e}")
    except json.JSONDecodeError as e:
        die(f"invalid JSON in {path}: {e}")
    for key in ("source", "vendor_root", "files"):
        if key not in data:
            die(f"manifest missing '{key}'")
    files = data["files"]
    if "base_sync" not in files or not isinstance(files["base_sync"], list):
        die("manifest files.base_sync must be a list")
    for key in ("intentional_fork", "generated", "unknown"):
        if key not in files:
            files[key] = []
        elif not isinstance(files[key], list):
            die(f"manifest files.{key} must be a list")
    return data


def classify_map(manifest: dict[str, Any]) -> dict[str, str]:
    """filename -> class. Refuse duplicate membership."""
    out: dict[str, str] = {}
    mapping = {
        "base_sync": "BASE_SYNC",
        "intentional_fork": "INTENTIONAL_FORK",
        "generated": "GENERATED",
        "unknown": "UNKNOWN",
    }
    for key, label in mapping.items():
        for name in manifest["files"][key]:
            if name in out:
                die(f"file listed twice in manifest: {name} ({out[name]} and {label})")
            out[name] = label
    return out


def resolve_hub_root(manifest: dict[str, Any], manifest_path: Path) -> Path:
    src = manifest["source"]
    env_key = (manifest.get("source_locate") or {}).get("env") or "ESPHUB_HUB_ROOT"
    env = os.environ.get(env_key)
    candidates: list[Path] = []
    if env:
        candidates.append(Path(env).expanduser())
    for rel in (manifest.get("source_locate") or {}).get("sibling_paths") or []:
        candidates.append((manifest_path.parent / rel).resolve())
    # Common lab layouts
    here = manifest_path.resolve()
    # Manifest inside ESP32.esp-hub (e.g. esp-hub-base/consumers/*.json)
    for i in range(0, min(6, len(here.parents))):
        candidates.append(here.parents[i])
    candidates.extend(
        [
            here.parents[3] / "esphub" / "ESP32.esp-hub" if len(here.parents) > 3 else Path("/"),
            Path("/home/martin/projects/esphub/ESP32.esp-hub"),
        ]
    )
    seen: set[Path] = set()
    for cand in candidates:
        try:
            cand = cand.resolve()
        except OSError:
            continue
        if cand in seen:
            continue
        seen.add(cand)
        marker = cand / "esp-hub-base" / "ProjectConfig.h"
        if marker.is_file():
            return cand
    die(
        f"SOURCE_UNAVAILABLE: esp-hub-base not found "
        f"(set {env_key} or place ESP32.esp-hub at a sibling path from the manifest)"
    )


def verify_pin(hub: Path, revision: str, version: str) -> None:
    try:
        tip = subprocess.check_output(
            ["git", "-C", str(hub), "rev-parse", "HEAD"], text=True
        ).strip()
    except (OSError, subprocess.CalledProcessError) as e:
        die(f"SOURCE_UNAVAILABLE: git rev-parse failed in {hub}: {e}")

    # Allow working tree HEAD == pin, or pin reachable
    try:
        resolved = subprocess.check_output(
            ["git", "-C", str(hub), "rev-parse", "--verify", revision], text=True
        ).strip()
    except subprocess.CalledProcessError:
        die(f"SOURCE_UNAVAILABLE: revision {revision} not in local git of {hub}")

    if resolved != revision and not revision.startswith(resolved[:7]):
        # rev-parse may expand short hashes; require full equality of resolved object
        if not (revision.startswith(resolved) or resolved.startswith(revision)):
            die(f"revision mismatch: asked {revision}, resolved {resolved}")

    blob = git_show(hub, revision, "esp-hub-base/ProjectConfig.h")
    if f'"{version}"' not in blob.decode("utf-8", errors="replace"):
        die(
            f"pin mismatch: revision {revision} ProjectConfig.h does not contain "
            f'FW_VERSION "{version}"'
        )
    # Prefer exact HEAD match for everyday lab use; warn if pin != HEAD tip
    if tip != resolved and not tip.startswith(resolved[:12]):
        print(
            f"NOTE: hub working HEAD is {tip[:12]}…; manifest pin is {resolved[:12]}… "
            f"(check/sync use the pin, not dirty working tree for BASE_SYNC blobs)",
            file=sys.stderr,
        )


def git_show(hub: Path, revision: str, rel: str) -> bytes:
    try:
        return subprocess.check_output(
            ["git", "-C", str(hub), "show", f"{revision}:{rel}"],
            stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        die(f"SOURCE_UNAVAILABLE: cannot git show {revision}:{rel}")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def vendor_path(manifest_path: Path, vendor_root: str, name: str) -> Path:
    root = (manifest_path.parent / vendor_root).resolve()
    return root / name


def sot_rel(manifest: dict[str, Any], name: str) -> str:
    sub = manifest["source"].get("core_subdir") or "esp-hub-base/src/core"
    return f"{sub.rstrip('/')}/{name}"


def cmd_check(manifest: dict[str, Any], manifest_path: Path) -> int:
    src = manifest["source"]
    hub = resolve_hub_root(manifest, manifest_path)
    verify_pin(hub, src["revision"], src["version"])
    classes = classify_map(manifest)

    consumer = manifest.get("consumer") or manifest_path.parent.name
    print(f"esp-hub-base consumer check: {consumer}")
    print(f"Source: {src['component']} {src['version']} @ {src['revision'][:12]}")
    print(f"Hub:    {hub}")
    print(f"Vendor: {(manifest_path.parent / manifest['vendor_root']).resolve()}")
    print()

    base_sync = manifest["files"]["base_sync"]
    drift = 0
    missing = 0
    print("BASE_SYNC")
    for name in base_sync:
        vp = vendor_path(manifest_path, manifest["vendor_root"], name)
        expected = git_show(hub, src["revision"], sot_rel(manifest, name))
        if not vp.is_file():
            print(f"  {name:28} MISSING")
            missing += 1
            continue
        actual = vp.read_bytes()
        if sha256(actual) == sha256(expected):
            print(f"  {name:28} MATCH")
        else:
            print(f"  {name:28} DRIFT")
            drift += 1

    def section(title: str, key: str) -> None:
        names = manifest["files"][key]
        if not names:
            return
        print()
        print(title)
        for name in names:
            vp = vendor_path(manifest_path, manifest["vendor_root"], name)
            status = "present" if vp.is_file() else "absent"
            print(f"  {name:28} {title.split()[0]} ({status})")

    section("INTENTIONAL_FORK", "intentional_fork")
    section("GENERATED — skipped", "generated")
    section("UNKNOWN / REVIEW", "unknown")

    print()
    if drift or missing:
        print(f"Result: DRIFT (base_sync drift={drift} missing={missing})")
        return 1
    print("Result: CLEAN")
    # informational counts
    print(
        f"Note: intentional_fork={len(manifest['files']['intentional_fork'])} "
        f"generated={len(manifest['files']['generated'])} "
        f"unknown={len(manifest['files']['unknown'])} (not errors)"
    )
    return 0


def guard_class(classes: dict[str, str], name: str) -> str:
    label = classes.get(name)
    if label is None:
        die(f"REFUSE: {name} is not listed in the manifest — will not sync")
    if label != "BASE_SYNC":
        die(f"REFUSE: {name} is classified {label} — sync will not overwrite")
    return label


def cmd_sync(manifest: dict[str, Any], manifest_path: Path, dry_run: bool) -> int:
    src = manifest["source"]
    hub = resolve_hub_root(manifest, manifest_path)
    verify_pin(hub, src["revision"], src["version"])
    classes = classify_map(manifest)

    print(f"Analyzer Base Sync{' (dry-run)' if dry_run else ''}")
    print(f"Source: {src['component']} {src['version']} @ {src['revision'][:12]}")
    print()

    updated = 0
    skipped_match = 0
    for name in manifest["files"]["base_sync"]:
        guard_class(classes, name)
        vp = vendor_path(manifest_path, manifest["vendor_root"], name)
        expected = git_show(hub, src["revision"], sot_rel(manifest, name))
        if vp.is_file() and sha256(vp.read_bytes()) == sha256(expected):
            print(f"  {name:28} MATCH (skip)")
            skipped_match += 1
            continue
        if dry_run:
            print(f"  {name:28} WOULD_UPDATE")
            updated += 1
            continue
        vp.parent.mkdir(parents=True, exist_ok=True)
        vp.write_bytes(expected)
        print(f"  {name:28} UPDATED")
        updated += 1

    # Explicit skip reporting for protected classes (never written)
    for label, key in (
        ("WOULD_SKIP_INTENTIONAL_FORK" if dry_run else "SKIP_INTENTIONAL_FORK", "intentional_fork"),
        ("WOULD_SKIP_GENERATED" if dry_run else "SKIP_GENERATED", "generated"),
        ("WOULD_SKIP_UNKNOWN" if dry_run else "SKIP_UNKNOWN", "unknown"),
    ):
        for name in manifest["files"][key]:
            # Re-assert protection
            if classes[name] == "BASE_SYNC":
                die("internal error: class map inconsistency")
            print(f"  {name:28} {label}")

    print()
    print(f"Result: {'DRY_RUN_OK' if dry_run else 'OK'} (updated={updated} already_match={skipped_match})")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        choices=("check", "sync"),
        help="check = verify BASE_SYNC; sync = restore BASE_SYNC only",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        required=True,
        help="Path to hub-base.manifest.json",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="With sync: show WOULD_UPDATE / WOULD_SKIP_* without writing",
    )
    args = parser.parse_args(argv)
    manifest_path = args.manifest.resolve()
    if not manifest_path.is_file():
        die(f"manifest not found: {manifest_path}")
    if args.dry_run and args.command != "sync":
        die("--dry-run is only valid with sync")

    manifest = load_manifest(manifest_path)
    if args.command == "check":
        return cmd_check(manifest, manifest_path)
    return cmd_sync(manifest, manifest_path, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
