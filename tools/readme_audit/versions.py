"""Version discovery for ESP32 family catalog sync + README audit.

stdlib only. Does not invent version sources — only reads what exists.
"""
from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import unquote

FW_VERSION_RE = re.compile(
    r'FW_VERSION\s*(?:=\s*)?(?:\\"|")([0-9][^"\\]+)(?:\\"|")'
)
DEFINE_FW_RE = re.compile(r'#define\s+FW_VERSION\s+"([^"]+)"')
PKG_VERSION_RE = re.compile(r'"version"\s*:\s*"([^"]+)"')
VERSION_BADGE_RE = re.compile(
    r"https://img\.shields\.io/badge/version-([^)\s]+?)(?:-blue|-green|-yellow|-orange|-red)?\)"
)
CURRENT_VERSION_RE = re.compile(r"Current version:\s*\*\*([^*]+)\*\*")

SKIP_PARTS = {".pio", "node_modules", ".git", "dist", "libraries", "build", ".venv"}


@dataclass
class VersionHit:
    source: str  # e.g. platformio.ini, ProjectConfig.h, VERSION, package.json
    value: str
    kind: str  # firmware | package | version_file


@dataclass
class VersionSnapshot:
    repo_id: str
    path: str
    policy: str
    hits: list[VersionHit] = field(default_factory=list)
    primary: str | None = None
    primary_source: str | None = None
    badge: str | None = None
    readme_current: str | None = None
    git_tag: str | None = None
    all_values: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "repo_id": self.repo_id,
            "path": self.path,
            "policy": self.policy,
            "primary": self.primary,
            "primary_source": self.primary_source,
            "all_values": self.all_values,
            "badge": self.badge,
            "readme_current": self.readme_current,
            "git_tag": self.git_tag,
            "hits": [
                {"source": h.source, "value": h.value, "kind": h.kind} for h in self.hits
            ],
        }


def decode_badge_version(raw: str) -> str:
    return unquote(raw.replace("--", "-"))


def version_sort_key(v: str) -> tuple:
    core = re.split(r"[-+]", v, maxsplit=1)[0]
    parts: list[int] = []
    for p in core.split("."):
        parts.append(int(p) if p.isdigit() else 0)
    return (tuple(parts), len(v), v)


def pick_primary_version(versions: set[str]) -> str | None:
    if not versions:
        return None
    return sorted(versions, key=version_sort_key)[-1]


def versions_aligned(a: str, b: str) -> bool:
    if not a or not b:
        return False
    if a == b:
        return True
    return a in b or b in a or b.startswith(a) or a.startswith(b)


def _skip(path: Path) -> bool:
    return any(p in path.parts for p in SKIP_PARTS)


_FW_FLAG_RE = re.compile(r'-DFW_VERSION=(?:\\"([^\\]+)\\"|\"([^\"]+)\")')


def _parse_ini_sections(text: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in text.splitlines():
        m = re.match(r"^\[([^\]]+)\]\s*$", line)
        if m:
            current = m.group(1).strip()
            sections.setdefault(current, [])
            continue
        if current is not None:
            sections[current].append(line)
    return sections


def _fw_flags_in_lines(lines: list[str]) -> list[str]:
    out: list[str] = []
    for line in lines:
        if line.lstrip().startswith(";") or line.lstrip().startswith("#"):
            continue
        for m in _FW_FLAG_RE.finditer(line):
            out.append(m.group(1) or m.group(2))
    return out


def _section_extends(lines: list[str]) -> str | None:
    for line in lines:
        m = re.match(r"^extends\s*=\s*(\S+)", line.strip())
        if m:
            return m.group(1).strip()
    return None


def _apply_pio_section_fw(effective: str | None, lines: list[str]) -> str | None:
    """Apply one PlatformIO section's build_flags / build_unflags to FW_VERSION."""
    in_unflags = False
    in_flags = False
    for line in lines:
        s = line.strip()
        if not s or s.startswith(";") or s.startswith("#"):
            continue
        if s.startswith("build_unflags"):
            in_unflags = True
            in_flags = False
            rest = s.split("=", 1)[1].strip() if "=" in s else ""
            for mfw in _FW_FLAG_RE.finditer(rest):
                val = mfw.group(1) or mfw.group(2)
                if effective == val:
                    effective = None
            continue
        if s.startswith("build_flags"):
            in_flags = True
            in_unflags = False
            rest = s.split("=", 1)[1].strip() if "=" in s else ""
            if rest and not rest.startswith("${"):
                for mfw in _FW_FLAG_RE.finditer(rest):
                    effective = mfw.group(1) or mfw.group(2)
            continue
        if re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*\s*=", s):
            in_unflags = False
            in_flags = False
            continue
        if in_unflags:
            for mfw in _FW_FLAG_RE.finditer(s):
                val = mfw.group(1) or mfw.group(2)
                if effective == val:
                    effective = None
        elif in_flags or s.startswith("-DFW_VERSION"):
            for mfw in _FW_FLAG_RE.finditer(s):
                effective = mfw.group(1) or mfw.group(2)
    return effective


def resolve_platformio_default_fw(repo: Path) -> tuple[str, str] | None:
    """Prefer PlatformIO default_envs effective FW_VERSION over max(semver).

    Multi-env repos (e.g. hu-probe) bump a non-default env for evidence without
    changing the public/default product version. Highest semver is then wrong.
    """
    for pio in list(repo.glob("**/platformio.ini"))[:20]:
        if _skip(pio):
            continue
        try:
            text = pio.read_text(errors="ignore")
        except OSError:
            continue
        m = re.search(r"^default_envs\s*=\s*([^\n#;]+)", text, re.M)
        if not m:
            continue
        default = m.group(1).strip().split(",")[0].strip()
        if not default:
            continue
        sections = _parse_ini_sections(text)
        leaf = f"env:{default}" if f"env:{default}" in sections else default
        if leaf not in sections:
            continue

        walk: list[str] = []

        def walk_extends(name: str) -> None:
            if name in walk or name not in sections:
                return
            ext = _section_extends(sections[name])
            if ext:
                parent = (
                    ext
                    if ext in sections
                    else (f"env:{ext}" if f"env:{ext}" in sections else ext)
                )
                walk_extends(parent)
            walk.append(name)

        # Shared [env] first when present, then extends chain ending at default
        if "env" in sections:
            walk.append("env")
        walk_extends(leaf)
        # Deduplicate while preserving order (env may appear twice)
        seen_w: set[str] = set()
        ordered: list[str] = []
        for name in walk:
            if name not in seen_w:
                seen_w.add(name)
                ordered.append(name)

        effective: str | None = None
        for name in ordered:
            effective = _apply_pio_section_fw(effective, sections[name])

        if effective:
            rel = str(pio.relative_to(repo))
            return effective, f"{rel}#default_envs={default}"
    return None


def collect_firmware_hits(repo: Path) -> list[VersionHit]:
    hits: list[VersionHit] = []
    patterns = (
        "**/ProjectConfig.h",
        "**/BuildFlags.h",
        "**/platformio.ini",
        "**/*.ino",
    )
    seen: set[tuple[str, str]] = set()
    files: list[Path] = []
    for pat in patterns:
        files.extend(repo.glob(pat))
    for f in files[:120]:
        if _skip(f):
            continue
        try:
            text = f.read_text(errors="ignore")
        except OSError:
            continue
        rel = str(f.relative_to(repo))
        found: set[str] = set()
        if f.name == "platformio.ini":
            for m in re.finditer(r'-DFW_VERSION=\\"([^\\]+)\\"', text):
                found.add(m.group(1))
            for m in re.finditer(r'-DFW_VERSION="([^"]+)"', text):
                found.add(m.group(1))
        for m in DEFINE_FW_RE.finditer(text):
            found.add(m.group(1))
        for m in FW_VERSION_RE.finditer(text):
            found.add(m.group(1))
        for v in found:
            key = (rel, v)
            if key in seen:
                continue
            seen.add(key)
            hits.append(VersionHit(source=rel, value=v, kind="firmware"))
    return hits


def collect_package_hits(repo: Path) -> list[VersionHit]:
    hits: list[VersionHit] = []
    for name in ("package.json", "io-package.json"):
        pkg = repo / name
        if not pkg.is_file():
            continue
        m = PKG_VERSION_RE.search(pkg.read_text(errors="ignore"))
        if m:
            hits.append(VersionHit(source=name, value=m.group(1), kind="package"))
    return hits


def collect_version_file_hits(repo: Path) -> list[VersionHit]:
    vf = repo / "VERSION"
    if not vf.is_file():
        return []
    try:
        line = vf.read_text(errors="ignore").strip().splitlines()[0].strip()
    except OSError:
        return []
    if not line or line.startswith("#"):
        return []
    return [VersionHit(source="VERSION", value=line, kind="version_file")]


def read_readme_versions(repo: Path) -> tuple[str | None, str | None]:
    readme = repo / "README.md"
    if not readme.is_file():
        return None, None
    text = readme.read_text(errors="ignore")
    badge_m = VERSION_BADGE_RE.search(text)
    badge = decode_badge_version(badge_m.group(1)) if badge_m else None
    cur_m = CURRENT_VERSION_RE.search(text)
    current = cur_m.group(1).strip() if cur_m else None
    return badge, current


def read_git_tag(repo: Path) -> str | None:
    """Latest tag if present — informational only, not SoT."""
    try:
        out = subprocess.check_output(
            ["git", "-C", str(repo), "describe", "--tags", "--abbrev=0"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return out.lstrip("v") if out else None
    except (subprocess.CalledProcessError, FileNotFoundError, OSError):
        return None


def resolve_policy(entry: dict[str, Any]) -> str:
    """version_policy: none | package | version_file | firmware (default)."""
    if "planning_no_firmware" in (entry.get("special_cases") or []):
        return "none"
    return entry.get("version_policy") or "firmware"


def discover_versions(entry: dict[str, Any], repo: Path) -> VersionSnapshot:
    policy = resolve_policy(entry)
    snap = VersionSnapshot(
        repo_id=entry["id"],
        path=str(repo),
        policy=policy,
    )
    snap.badge, snap.readme_current = read_readme_versions(repo)
    snap.git_tag = read_git_tag(repo)

    if policy == "none":
        return snap

    fw = collect_firmware_hits(repo)
    pkg = collect_package_hits(repo)
    vf = collect_version_file_hits(repo)
    snap.hits = fw + pkg + vf
    snap.all_values = sorted({h.value for h in snap.hits}, key=version_sort_key)

    if policy == "package":
        pkg_vals = {h.value for h in pkg}
        snap.primary = pick_primary_version(pkg_vals) or pick_primary_version(
            {h.value for h in snap.hits}
        )
        if snap.primary:
            for h in pkg + snap.hits:
                if h.value == snap.primary:
                    snap.primary_source = h.source
                    break
    elif policy == "version_file":
        if vf:
            snap.primary = vf[0].value
            snap.primary_source = vf[0].source
        else:
            # Fall back to firmware if VERSION missing
            vals = {h.value for h in fw}
            snap.primary = pick_primary_version(vals)
            if snap.primary:
                for h in fw:
                    if h.value == snap.primary:
                        snap.primary_source = h.source
                        break
    else:  # firmware
        # Prefer PlatformIO default_envs when present (avoids multi-env max false primary)
        pio_default = resolve_platformio_default_fw(repo)
        vals = {h.value for h in fw}
        if pio_default:
            snap.primary, snap.primary_source = pio_default
        elif vals:
            snap.primary = pick_primary_version(vals)
            for h in fw:
                if h.value == snap.primary:
                    snap.primary_source = h.source
                    break
        elif pkg:
            snap.primary = pick_primary_version({h.value for h in pkg})
            snap.primary_source = pkg[0].source
        elif vf:
            snap.primary = vf[0].value
            snap.primary_source = vf[0].source

    return snap


def drift_status(
    catalog_version: str | None,
    snap: VersionSnapshot,
) -> list[dict[str, str]]:
    """Return drift rows with status: CONFIRMED_MATCH | DRIFT | EXPECTED_DIFFERENCE | UNKNOWN | NOT_APPLICABLE."""
    rows: list[dict[str, str]] = []
    if snap.policy == "none":
        rows.append(
            {
                "pair": "version",
                "status": "NOT_APPLICABLE",
                "detail": "planning / no firmware version policy",
            }
        )
        return rows

    primary = snap.primary
    if catalog_version and primary:
        st = (
            "CONFIRMED_MATCH"
            if versions_aligned(catalog_version, primary)
            else "DRIFT"
        )
        rows.append(
            {
                "pair": "catalog_vs_code",
                "status": st,
                "detail": f"catalog={catalog_version} code={primary} ({snap.primary_source})",
            }
        )
    elif not primary:
        rows.append(
            {
                "pair": "code",
                "status": "UNKNOWN",
                "detail": "no firmware/package/VERSION source resolved",
            }
        )

    ref = catalog_version or primary
    if snap.badge and ref:
        st = "CONFIRMED_MATCH" if versions_aligned(snap.badge, ref) else "DRIFT"
        rows.append(
            {
                "pair": "badge_vs_catalog_or_code",
                "status": st,
                "detail": f"badge={snap.badge} ref={ref}",
            }
        )
    elif not snap.badge:
        rows.append(
            {
                "pair": "badge",
                "status": "NOT_APPLICABLE",
                "detail": "no version badge in README",
            }
        )

    if snap.readme_current and ref:
        st = (
            "CONFIRMED_MATCH"
            if versions_aligned(snap.readme_current, ref)
            else "DRIFT"
        )
        rows.append(
            {
                "pair": "readme_current_vs_ref",
                "status": st,
                "detail": f"current={snap.readme_current} ref={ref}",
            }
        )

    # Git tags: never SoT; only annotate when present and different
    if snap.git_tag and ref:
        if versions_aligned(snap.git_tag, ref):
            rows.append(
                {
                    "pair": "git_tag",
                    "status": "CONFIRMED_MATCH",
                    "detail": f"tag={snap.git_tag}",
                }
            )
        else:
            rows.append(
                {
                    "pair": "git_tag",
                    "status": "EXPECTED_DIFFERENCE",
                    "detail": (
                        f"tag={snap.git_tag} vs ref={ref} — tags are not version SoT "
                        "(often lag releases)"
                    ),
                }
            )
    else:
        rows.append(
            {
                "pair": "git_tag",
                "status": "NOT_APPLICABLE",
                "detail": "no git tag or no ref",
            }
        )

    if len(snap.all_values) > 1:
        rows.append(
            {
                "pair": "multi_env",
                "status": "EXPECTED_DIFFERENCE",
                "detail": f"multiple code versions present: {snap.all_values}",
            }
        )

    return rows
