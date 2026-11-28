#!/usr/bin/env python3
"""ESP32 family README quality audit (stdlib only).

Normative source: ESP32.esp-hub/README-DESIGN.md
Catalog: tools/readme_audit/catalog.json

Offline by default. Optional --check-remote for cautious HTTP HEAD on
github.com / paypal links (skipped for shields.io noise).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from collections import Counter
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urlparse

_TOOL_DIR = Path(__file__).resolve().parent
if str(_TOOL_DIR) not in sys.path:
    sys.path.insert(0, str(_TOOL_DIR))

from versions import (  # noqa: E402
    discover_versions,
    drift_status,
    versions_aligned,
)

SEVERITIES = ("PASS", "WARN", "FAIL", "REVIEW", "N/A")

CLASS_LINE_RE = re.compile(
    r"`?MPunktBPunkt ESP32 · ([^`\n]+)`?",
)
H1_RE = re.compile(r"^#\s+(.+)$", re.M)
HEADING_RE = re.compile(r"^##\s+(.+?)\s*$", re.M)
MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
MD_IMG_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
HTML_IMG_RE = re.compile(r"<img[^>]+src=[\"']([^\"']+)[\"']", re.I)
VERSION_BADGE_RE = re.compile(
    r"https://img\.shields\.io/badge/version-([^)\s]+?)(?:-blue|-green|-yellow|-orange|-red)?\)"
)
DONATE_URL_RE = re.compile(
    r"https://www\.paypal\.com/donate/\?[^\s\)\"']+", re.I
)
LICENSE_HEADINGS = {
    "license & support",
    "lizenz & support",
}
RELEASE_HEADINGS = {"releases"}
TECH_EVIDENCE_HEADINGS = {
    "technical evidence",
    "technology-audit",
    "technology audit",
}
OVERVIEW_HEADINGS = {"overview", "überblick", "ueberblick"}

# Cautious secret heuristics — REVIEW only, never auto-edit.
SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "possible private key block",
        re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    ),
    (
        "possible WireGuard private key assignment",
        re.compile(r"(?i)PrivateKey\s*=\s*[A-Za-z0-9+/=]{20,}"),
    ),
    (
        "possible API token assignment",
        re.compile(
            r"(?i)(api[_-]?key|access[_-]?token|auth[_-]?token|secret[_-]?key)\s*[:=]\s*['\"][^'\"]{12,}['\"]"
        ),
    ),
    (
        "possible password assignment",
        re.compile(r"(?i)(password|passwd|wifi[_-]?psk)\s*[:=]\s*['\"][^'\"]{4,}['\"]"),
    ),
]

DUMMY_HINTS = (
    "example",
    "dummy",
    "placeholder",
    "changeme",
    "your-",
    "xxx",
    "todo",
    "<",
    "redacted",
)


@dataclass
class Finding:
    check: str
    status: str
    message: str
    evidence: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class RepoResult:
    repository: str
    class_name: str
    path: str
    readme: bool
    checks: list[Finding] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    special_cases: list[str] = field(default_factory=list)
    overall: str = "PASS"

    def add(self, finding: Finding) -> None:
        self.checks.append(finding)
        if finding.status == "WARN":
            self.warnings.append(f"{finding.check}: {finding.message}")
        elif finding.status == "FAIL":
            self.errors.append(f"{finding.check}: {finding.message}")
        elif finding.status == "REVIEW":
            self.warnings.append(f"{finding.check}: {finding.message}")

    def finalize(self) -> None:
        statuses = {c.status for c in self.checks}
        if "FAIL" in statuses:
            self.overall = "FAIL"
        elif "REVIEW" in statuses or "WARN" in statuses:
            self.overall = "PASS WITH REVIEW"
        else:
            self.overall = "PASS"

    def to_dict(self) -> dict[str, Any]:
        return {
            "repository": self.repository,
            "class": self.class_name,
            "path": self.path,
            "readme": self.readme,
            "checks": [c.to_dict() for c in self.checks],
            "warnings": self.warnings,
            "errors": self.errors,
            "special_cases": self.special_cases,
            "overall": self.overall,
        }


def tool_dir() -> Path:
    return Path(__file__).resolve().parent


def hub_root() -> Path:
    return tool_dir().parents[1]  # .../ESP32.esp-hub


def load_catalog() -> dict[str, Any]:
    path = tool_dir() / "catalog.json"
    return json.loads(path.read_text(encoding="utf-8"))


def resolve_workspace(explicit: Path | None) -> tuple[Path, Path]:
    """Return (esphub_root, projects_root)."""
    if explicit:
        esphub = explicit.resolve()
        projects = esphub.parent
        return esphub, projects
    hub = hub_root()
    esphub = hub.parent
    projects = esphub.parent
    return esphub, projects


def resolve_repo_path(entry: dict[str, Any], esphub: Path, projects: Path) -> Path | None:
    layout = entry["layout"]
    if layout.startswith("esphub/"):
        candidate = esphub / layout[len("esphub/") :]
    elif layout.startswith("projects/"):
        candidate = projects / layout[len("projects/") :]
    else:
        candidate = Path(layout)
    if candidate.is_dir():
        return candidate
    # Fallback: github-named sibling under esphub or projects
    for base in (esphub, projects, esphub / "nodes"):
        alt = base / entry["id"]
        if alt.is_dir():
            return alt
        alt2 = base / entry["github"]
        if alt2.is_dir():
            return alt2
    return None


def headings(text: str) -> list[str]:
    return [m.group(1).strip() for m in HEADING_RE.finditer(text)]


def has_heading(text: str, names: set[str]) -> bool:
    return any(h.lower() in names for h in headings(text))


def extract_links(text: str) -> list[tuple[str, str]]:
    """Return list of (kind_hint, url)."""
    out: list[tuple[str, str]] = []
    for m in MD_LINK_RE.finditer(text):
        url = m.group(1).strip()
        if url.startswith("#") or url.startswith("mailto:"):
            continue
        out.append(("link", url.split()[0]))
    for m in MD_IMG_RE.finditer(text):
        out.append(("image", m.group(1).strip().split()[0]))
    for m in HTML_IMG_RE.finditer(text):
        out.append(("image", m.group(1).strip().split()[0]))
    return out


def classify_url(url: str) -> str:
    if url.startswith(("http://", "https://")):
        host = urlparse(url).netloc.lower()
        if "paypal.com" in host:
            return "DONATE"
        if "github.com" in host and "technology-audit" in url:
            return "AUDIT"
        if "github.com" in host:
            return "GITHUB"
        if "img.shields.io" in host:
            return "BADGE"
        return "EXTERNAL"
    return "LOCAL-ASSET" if url.startswith(("docs/", "./", "../")) or "/" in url or "." in url else "INTERNAL"


def find_code_versions(repo: Path, entry: dict[str, Any] | None = None) -> set[str]:
    """Collect code versions via shared discovery (policy-aware when entry given)."""
    if entry is None:
        entry = {"id": repo.name, "version_policy": "firmware", "special_cases": []}
    snap = discover_versions(entry, repo)
    return set(snap.all_values)


def sniff_license_kind(repo: Path) -> str | None:
    files = list(repo.glob("LICENSE*")) + list(repo.glob("COPYING*"))
    if not files:
        return None
    text = files[0].read_text(errors="ignore")[:4000]
    if "GNU GENERAL PUBLIC LICENSE" in text and "Version 3" in text:
        return "GPL-3.0"
    if "MIT License" in text or re.search(r"\bMIT\b", text):
        return "MIT"
    return "OTHER"


def remote_ok(url: str, timeout: float = 8.0) -> tuple[bool, str]:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "esp32-readme-audit/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            code = getattr(resp, "status", 200)
            return (200 <= int(code) < 400, f"HTTP {code}")
    except urllib.error.HTTPError as e:
        # Some hosts disallow HEAD — try GET lightly
        if e.code in (403, 405):
            try:
                req2 = urllib.request.Request(
                    url, method="GET", headers={"User-Agent": "esp32-readme-audit/1.0"}
                )
                with urllib.request.urlopen(req2, timeout=timeout) as resp:
                    code = getattr(resp, "status", 200)
                    return (200 <= int(code) < 400, f"HTTP {code} (GET)")
            except Exception as e2:  # noqa: BLE001
                return False, str(e2)
        return False, f"HTTP {e.code}"
    except Exception as e:  # noqa: BLE001
        return False, str(e)


def audit_secrets(text: str, path: str) -> list[Finding]:
    findings: list[Finding] = []
    lines = text.splitlines()
    for i, line in enumerate(lines, 1):
        low = line.lower()
        if any(h in low for h in DUMMY_HINTS):
            continue
        # Skip markdown table separators / short lines
        if len(line.strip()) < 8:
            continue
        for reason, pat in SECRET_PATTERNS:
            if pat.search(line):
                findings.append(
                    Finding(
                        check="secrets",
                        status="REVIEW",
                        message=f"Potential secret: {path}:{i}",
                        evidence=f"Reason: {reason}. Action: REVIEW",
                    )
                )
                break
    return findings


def audit_repo(
    entry: dict[str, Any],
    repo_path: Path,
    catalog: dict[str, Any],
    audit_projects: Path | None,
    check_remote: bool,
) -> RepoResult:
    result = RepoResult(
        repository=entry["id"],
        class_name=entry["class"],
        path=str(repo_path),
        readme=False,
        special_cases=list(entry.get("special_cases") or []),
    )
    readme = repo_path / "README.md"
    if not readme.exists():
        result.add(Finding("readme", "FAIL", "README.md missing"))
        result.finalize()
        return result

    result.readme = True
    text = readme.read_text(encoding="utf-8", errors="replace")
    result.add(Finding("readme", "PASS", "README.md present"))

    # H1
    h1s = H1_RE.findall(text)
    if not h1s:
        result.add(Finding("h1", "FAIL", "No H1 title"))
    else:
        result.add(Finding("h1", "PASS", f"H1: {h1s[0].strip()[:80]}"))

    # Description (bold or blockquote in first 40 lines)
    head = "\n".join(text.splitlines()[:40])
    if re.search(r"^\*\*[^*].+\*\*\s*$", head, re.M) or re.search(r"^>", head, re.M):
        result.add(Finding("description", "PASS", "Short description present near header"))
    else:
        # Some repos put prose immediately under class line
        if len(text.splitlines()) > 5:
            result.add(
                Finding(
                    "description",
                    "WARN",
                    "No bold one-liner or blockquote near header",
                )
            )
        else:
            result.add(Finding("description", "FAIL", "Missing short description"))

    # Class line
    expected_label = entry["class_label"]
    m = CLASS_LINE_RE.search(text)
    if not m:
        result.add(Finding("class", "FAIL", "Missing MPunktBPunkt ESP32 class line"))
    else:
        got = m.group(1).strip()
        if got == expected_label:
            result.add(Finding("class", "PASS", f"Class line: {got}"))
        else:
            result.add(
                Finding(
                    "class",
                    "WARN",
                    f"Class label '{got}' differs from catalog '{expected_label}'",
                    evidence="Catalog follows README-DESIGN.md",
                )
            )

    # Required sections
    if has_heading(text, LICENSE_HEADINGS):
        result.add(Finding("license_section", "PASS", "License & Support / Lizenz & Support present"))
    else:
        result.add(Finding("license_section", "FAIL", "Missing License & Support section"))

    if has_heading(text, RELEASE_HEADINGS):
        result.add(Finding("releases", "PASS", "Releases section present"))
    else:
        result.add(Finding("releases", "FAIL", "Missing Releases section"))

    if has_heading(text, OVERVIEW_HEADINGS):
        result.add(Finding("overview", "PASS", "Overview/Überblick present"))
    else:
        result.add(Finding("overview", "WARN", "Overview/Überblick heading not found (recommended)"))

    # Header donate ban
    header_lines = text.splitlines()[:12]
    if any("Donate" in ln and "paypal" in ln.lower() for ln in header_lines):
        result.add(
            Finding(
                "donate_placement",
                "FAIL",
                "Donate badge appears in header; DESIGN places it under License & Support",
            )
        )
    else:
        result.add(Finding("donate_placement", "PASS", "No Donate badge in header"))

    # Donate URL
    donate_urls = DONATE_URL_RE.findall(text)
    family = catalog["family_donate_url"]
    if entry.get("expects_donate"):
        if not donate_urls:
            result.add(Finding("donate", "REVIEW", "Donate expected but no PayPal URL found"))
        else:
            bad = [u for u in donate_urls if u != family]
            if bad:
                result.add(
                    Finding(
                        "donate",
                        "REVIEW",
                        "Non-family PayPal URL(s) present — do not auto-change",
                        evidence="; ".join(bad),
                    )
                )
            else:
                result.add(Finding("donate", "PASS", "Family PayPal URL present and exact"))
    else:
        result.add(Finding("donate", "N/A", "Donate not required for this catalog entry"))

    # License file
    lic_kind = sniff_license_kind(repo_path)
    missing_lic = "missing_license_file" in result.special_cases
    if lic_kind:
        result.add(Finding("license_file", "PASS", f"LICENSE present ({lic_kind})"))
        # Consistency with badge/text
        low = text.lower()
        if lic_kind == "GPL-3.0" and ("gpl" not in low and "general public" not in low):
            result.add(Finding("license_consistency", "WARN", "GPL LICENSE file but README lacks GPL mention"))
        elif lic_kind == "MIT" and "mit" not in low:
            result.add(Finding("license_consistency", "WARN", "MIT LICENSE file but README lacks MIT mention"))
        else:
            result.add(Finding("license_consistency", "PASS", "License mention plausible vs LICENSE file"))
    elif missing_lic:
        result.add(
            Finding(
                "license_file",
                "REVIEW",
                "MISSING LICENSE — known special case; do not invent GPL/MIT",
            )
        )
    else:
        result.add(Finding("license_file", "REVIEW", "No LICENSE file found"))

    # Technology evidence
    slug = entry.get("audit_slug")
    audit_dir_ok = None
    if audit_projects and slug:
        audit_dir_ok = (audit_projects / slug).is_dir()
    has_te_heading = has_heading(text, TECH_EVIDENCE_HEADINGS)
    has_audit_link = "technology-audit" in text
    if audit_dir_ok is True:
        if has_te_heading or has_audit_link:
            # Prefer link containing slug
            if slug and slug in text:
                result.add(
                    Finding(
                        "technology_audit",
                        "PASS",
                        f"Audit link/section present for slug {slug}",
                    )
                )
            else:
                result.add(
                    Finding(
                        "technology_audit",
                        "WARN",
                        f"technology-audit mentioned but slug '{slug}' not found in README",
                    )
                )
        else:
            result.add(
                Finding(
                    "technology_audit",
                    "FAIL",
                    f"Audit project {slug} exists but README lacks Technical Evidence / audit link",
                )
            )
    elif audit_dir_ok is False:
        result.add(
            Finding(
                "technology_audit",
                "REVIEW",
                f"Catalog slug {slug} not found under local technology-audit/projects",
            )
        )
    else:
        # No local audit tree — only check link shape
        if has_audit_link or has_te_heading:
            result.add(
                Finding(
                    "technology_audit",
                    "PASS",
                    "Audit reference present (local audit tree not available to verify slug)",
                )
            )
        else:
            result.add(
                Finding(
                    "technology_audit",
                    "WARN",
                    "No technology-audit reference and local audit tree unavailable",
                )
            )

    # Version badge / catalog / code drift (shared discovery)
    snap = discover_versions(entry, repo_path)
    badge_ver = snap.badge
    code_versions = set(snap.all_values)
    code_ver = snap.primary
    catalog_ver = entry.get("version")
    expects_badge = entry.get("expects_version_badge", True)
    if "planning_no_firmware" in result.special_cases or snap.policy == "none":
        result.add(Finding("version", "N/A", "Planning / no firmware version yet"))
    else:
        if expects_badge:
            if not badge_ver:
                result.add(Finding("version_badge", "WARN", "Version badge missing"))
            else:
                result.add(Finding("version_badge", "PASS", f"Badge version {badge_ver}"))
        else:
            result.add(
                Finding(
                    "version_badge",
                    "N/A",
                    "Version badge not required (catalog expects_version_badge=false)",
                )
            )

        rel_ver = snap.readme_current
        if badge_ver and rel_ver and not versions_aligned(badge_ver, rel_ver):
            result.add(
                Finding(
                    "version_consistency",
                    "WARN",
                    f"Badge ({badge_ver}) vs Releases ({rel_ver}) differ",
                )
            )

        # Structured drift vs catalog SoT field (filled by catalog_sync.py)
        for row in drift_status(catalog_ver if isinstance(catalog_ver, str) else None, snap):
            pair = row["pair"]
            st = row["status"]
            detail = row["detail"]
            if st == "CONFIRMED_MATCH":
                result.add(Finding(f"version_drift:{pair}", "PASS", f"{st}: {detail}"))
            elif st == "DRIFT":
                # Real documentation/code mismatch — REVIEW, never auto-edit
                result.add(Finding(f"version_drift:{pair}", "REVIEW", f"{st}: {detail}"))
            elif st == "EXPECTED_DIFFERENCE":
                result.add(Finding(f"version_drift:{pair}", "PASS", f"{st}: {detail}"))
            elif st == "UNKNOWN":
                result.add(Finding(f"version_drift:{pair}", "WARN", f"{st}: {detail}"))
            else:  # NOT_APPLICABLE
                result.add(Finding(f"version_drift:{pair}", "N/A", f"{st}: {detail}"))

        if code_versions and badge_ver and expects_badge:
            aligned = any(versions_aligned(badge_ver, v) for v in code_versions)
            if aligned:
                result.add(
                    Finding(
                        "version_consistency",
                        "PASS",
                        f"Badge aligns with code version(s) {sorted(code_versions)}",
                    )
                )
            else:
                result.add(
                    Finding(
                        "version_consistency",
                        "REVIEW",
                        f"Badge {badge_ver} vs code {sorted(code_versions)} — do not auto-change",
                    )
                )
        elif code_ver and not badge_ver and expects_badge:
            result.add(
                Finding(
                    "version_consistency",
                    "REVIEW",
                    f"Code version {code_ver} but no badge",
                )
            )
        elif badge_ver and not code_versions:
            result.add(
                Finding(
                    "version_consistency",
                    "WARN",
                    "Badge present but FW_VERSION/package version not uniquely resolved",
                )
            )
        if catalog_ver and code_ver and not versions_aligned(str(catalog_ver), code_ver):
            result.add(
                Finding(
                    "version_catalog",
                    "REVIEW",
                    f"catalog.version={catalog_ver} stale vs code={code_ver}; run catalog_sync.py",
                )
            )
        elif catalog_ver and code_ver:
            result.add(
                Finding(
                    "version_catalog",
                    "PASS",
                    f"catalog.version={catalog_ver} matches code SoT ({snap.primary_source})",
                )
            )

    # Build badge inventiveness
    has_workflows = (repo_path / ".github" / "workflows").is_dir() and any(
        (repo_path / ".github" / "workflows").glob("*.yml")
    ) or any((repo_path / ".github" / "workflows").glob("*.yaml"))
    build_badge = bool(re.search(r"github\.com/.+/actions/workflows/.+/badge\.svg", text))
    if build_badge and not has_workflows:
        result.add(
            Finding(
                "build_badge",
                "FAIL",
                "Build badge present but no .github/workflows found",
            )
        )
    elif build_badge and has_workflows:
        result.add(Finding("build_badge", "PASS", "Build badge matches existing workflows"))
    elif has_workflows and not build_badge:
        result.add(Finding("build_badge", "WARN", "Workflows exist but no Build badge (optional)"))
    else:
        result.add(Finding("build_badge", "N/A", "No workflows / no build badge"))

    # Links & assets (offline)
    broken_local = 0
    checked_local = 0
    for kind, url in extract_links(text):
        cat = classify_url(url)
        if cat in {"LOCAL-ASSET", "INTERNAL"} or (
            not url.startswith("http") and not url.startswith("#")
        ):
            # strip anchors
            path_part = url.split("#", 1)[0].split("?", 1)[0]
            if not path_part or path_part.startswith(("mailto:", "tel:")):
                continue
            # shields relative? skip
            if path_part.startswith("http"):
                continue
            target = (repo_path / path_part).resolve()
            checked_local += 1
            try:
                target.relative_to(repo_path.resolve())
            except ValueError:
                # allow .. into repo only
                pass
            if not target.exists():
                broken_local += 1
                result.add(
                    Finding(
                        "assets" if kind == "image" else "links",
                        "FAIL",
                        f"Missing local target: {url}",
                    )
                )
    if broken_local == 0:
        result.add(
            Finding(
                "assets",
                "PASS",
                f"Local README targets OK ({checked_local} checked)",
            )
        )

    if check_remote:
        seen: set[str] = set()
        for _, url in extract_links(text):
            cat = classify_url(url)
            if cat not in {"GITHUB", "AUDIT", "DONATE"}:
                continue
            if url in seen:
                continue
            seen.add(url)
            ok, detail = remote_ok(url)
            if ok:
                result.add(Finding("remote_links", "PASS", f"{cat} OK: {url}", evidence=detail))
            else:
                result.add(
                    Finding(
                        "remote_links",
                        "WARN",
                        f"{cat} check failed: {url}",
                        evidence=detail,
                    )
                )

    # Validation / boundaries for lab/analyzer
    if entry["class"] in {"LAB", "ANALYZER"} or "hard_boundaries" in result.special_cases:
        if re.search(
            r"(?i)(nicht\s*claim|not claimed|das ist es nicht|what it is not|not supported|boundaries)",
            text,
        ):
            result.add(Finding("validation", "PASS", "Boundary / validation language present"))
        else:
            result.add(
                Finding(
                    "validation",
                    "WARN",
                    "LAB/ANALYZER without explicit boundary wording (recommended)",
                )
            )

    # Secrets
    for f in audit_secrets(text, "README.md"):
        result.add(f)
    if not any(c.check == "secrets" for c in result.checks):
        result.add(Finding("secrets", "PASS", "No high-confidence secret patterns in README"))

    # Web UI recommended mention
    if entry.get("has_web_ui"):
        if re.search(r"(?i)(web-?ui|web interface|weboberfläche|http://)", text):
            result.add(Finding("web_ui", "PASS", "Web UI mentioned"))
        else:
            result.add(Finding("web_ui", "WARN", "has_web_ui=true but README lacks Web-UI mention"))
    else:
        result.add(Finding("web_ui", "N/A", "No Web UI expected"))

    # Screenshot policy (Phase 3M) — never FAIL solely for absence.
    # DESIGN: screenshots where useful; verify referenced assets; recommend for UI-centric.
    shot_exp = entry.get("screenshot_expectation", "optional")
    # Images referenced under docs/screenshots/ (or ergometer/screenshots)
    shot_refs = []
    for kind, url in extract_links(text):
        if kind != "image":
            continue
        path_part = url.split("#", 1)[0].split("?", 1)[0]
        if re.search(r"(?i)screenshots?/", path_part):
            shot_refs.append(path_part)
    missing_shots = []
    for rel in shot_refs:
        target = (repo_path / rel).resolve()
        if not target.is_file():
            missing_shots.append(rel)
    if missing_shots:
        result.add(
            Finding(
                "screenshots",
                "FAIL",
                "README references missing screenshot asset(s)",
                evidence="; ".join(missing_shots),
            )
        )
    elif shot_refs:
        result.add(
            Finding(
                "screenshots",
                "PASS",
                f"Referenced screenshot asset(s) present ({len(shot_refs)})",
                evidence="; ".join(shot_refs),
            )
        )
    elif shot_exp == "blocked":
        result.add(
            Finding(
                "screenshots",
                "N/A",
                "Screenshot capture blocked (no deterministic live target) — not required",
            )
        )
    elif shot_exp == "not_useful":
        result.add(Finding("screenshots", "N/A", "Screenshot not useful for this project class"))
    elif shot_exp == "recommended" and entry.get("has_web_ui"):
        result.add(
            Finding(
                "screenshots",
                "WARN",
                "WebUI project: screenshot recommended (DESIGN) but README embeds none yet",
            )
        )
    else:
        result.add(
            Finding(
                "screenshots",
                "N/A",
                f"No screenshot embed (expectation={shot_exp})",
            )
        )

    result.finalize()
    return result


def aggregate(results: list[RepoResult]) -> dict[str, Counter]:
    buckets = {
        "readme_structure": Counter(),
        "links_assets": Counter(),
        "license": Counter(),
        "donate": Counter(),
        "technology_audit": Counter(),
        "version": Counter(),
        "secrets": Counter(),
        "screenshots": Counter(),
        "overall": Counter(),
    }
    struct_checks = {
        "readme",
        "h1",
        "description",
        "class",
        "license_section",
        "releases",
        "donate_placement",
        "overview",
    }
    for r in results:
        buckets["overall"][r.overall] += 1
        for c in r.checks:
            st = c.status
            if c.check in struct_checks:
                # worst per repo later — here count findings
                buckets["readme_structure"][st] += 1
            if c.check in {"links", "assets", "remote_links"}:
                buckets["links_assets"][st] += 1
            if c.check.startswith("license"):
                buckets["license"][st] += 1
            if c.check == "donate":
                buckets["donate"][st] += 1
            if c.check == "technology_audit":
                buckets["technology_audit"][st] += 1
            if c.check.startswith("version"):
                buckets["version"][st] += 1
            if c.check == "secrets":
                buckets["secrets"][st] += 1
            if c.check == "screenshots":
                buckets["screenshots"][st] += 1
    return buckets


def overall_from_results(results: list[RepoResult]) -> str:
    if any(r.overall == "FAIL" for r in results):
        return "FAIL"
    if any(r.overall == "PASS WITH REVIEW" for r in results):
        return "PASS WITH REVIEW"
    return "PASS"


def render_report(
    results: list[RepoResult],
    catalog: dict[str, Any],
    generated_at: str,
) -> str:
    buckets = aggregate(results)
    lines: list[str] = []
    lines.append("# ESP32 README Quality Audit")
    lines.append("")
    lines.append(f"Generated: `{generated_at}`")
    lines.append("")
    lines.append(f"Repositories: **{len(results)}**")
    lines.append("")
    lines.append("Normative design: `README-DESIGN.md` · Catalog: `tools/readme_audit/catalog.json`")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append("```")
    lines.append("ESP32 README Quality Audit")
    lines.append("==========================")
    lines.append("")
    lines.append(f"Repositories: {len(results)}")
    lines.append("")

    def dump(title: str, key: str, interesting: Iterable[str] = ("PASS", "WARN", "FAIL", "REVIEW", "N/A")):
        lines.append(title)
        c = buckets[key]
        for st in interesting:
            if c[st]:
                lines.append(f"    {st:8} {c[st]}")
        if not any(c[st] for st in interesting):
            lines.append("    (no findings)")
        lines.append("")

    dump("README structure (finding counts)", "readme_structure")
    dump("Links / assets", "links_assets")
    dump("License", "license")
    dump("Donate", "donate")
    dump("Technology Audit", "technology_audit")
    dump("Version", "version")
    dump("Potential secrets", "secrets")
    lines.append("Overall (per repository)")
    oc = buckets["overall"]
    for st in ("PASS", "PASS WITH REVIEW", "FAIL"):
        lines.append(f"    {st:18} {oc[st]}")
    lines.append("")
    lines.append(f"Overall family: {overall_from_results(results)}")
    lines.append("```")
    lines.append("")
    lines.append("## Per repository")
    lines.append("")
    lines.append("| Repository | Class | Overall | WARN/REVIEW | FAIL |")
    lines.append("|------------|-------|---------|-------------|------|")
    for r in results:
        wr = sum(1 for c in r.checks if c.status in {"WARN", "REVIEW"})
        fl = sum(1 for c in r.checks if c.status == "FAIL")
        lines.append(f"| {r.repository} | {r.class_name} | {r.overall} | {wr} | {fl} |")
    lines.append("")
    lines.append("## Findings requiring attention")
    lines.append("")
    any_finding = False
    for r in results:
        notable = [c for c in r.checks if c.status in {"FAIL", "REVIEW", "WARN"}]
        if not notable:
            continue
        any_finding = True
        lines.append(f"### {r.repository}")
        lines.append("")
        if r.special_cases:
            lines.append(f"Special cases: `{', '.join(r.special_cases)}`")
            lines.append("")
        for c in notable:
            lines.append(f"- **{c.status}** `{c.check}` — {c.message}")
            if c.evidence:
                lines.append(f"  - Evidence: {c.evidence}")
        lines.append("")
    if not any_finding:
        lines.append("_No WARN/REVIEW/FAIL findings._")
        lines.append("")
    lines.append("## How to regenerate")
    lines.append("")
    lines.append("```bash")
    lines.append("python3 tools/readme_audit/audit.py")
    lines.append("# optional remote checks:")
    lines.append("python3 tools/readme_audit/audit.py --check-remote")
    lines.append("```")
    lines.append("")
    return "\n".join(lines)


def phase2_result_block(results: list[RepoResult]) -> str:
    """Compact PHASE 2 RESULT for CLI stdout."""
    def count_status(check_names: set[str], statuses: set[str]) -> int:
        n = 0
        for r in results:
            # per-repo worst for that group
            sts = {c.status for c in r.checks if c.check in check_names}
            if sts & statuses:
                n += 1
        return n

    def count_repo_overall(label: str) -> int:
        return sum(1 for r in results if r.overall == label)

    # Structure: fail if any FAIL among structure checks
    struct = {"readme", "h1", "description", "class", "license_section", "releases", "donate_placement"}
    def repo_bucket(check_names: set[str]) -> tuple[int, int, int]:
        p = w = f = 0
        for r in results:
            sts = {c.status for c in r.checks if c.check in check_names}
            if "FAIL" in sts:
                f += 1
            elif "REVIEW" in sts or "WARN" in sts:
                w += 1
            else:
                p += 1
        return p, w, f

    sp, sw, sf = repo_bucket(struct)
    lp, lw, lf = repo_bucket({"links", "assets", "remote_links"})
    ap, aw, af = repo_bucket({"assets"})
    lic_p, lic_w, lic_f = repo_bucket({"license_file", "license_section", "license_consistency"})
    # Treat REVIEW as review for license
    lic_review = sum(
        1
        for r in results
        if any(c.check.startswith("license") and c.status == "REVIEW" for c in r.checks)
    )
    lic_pass = sum(
        1
        for r in results
        if not any(
            c.check.startswith("license") and c.status in {"FAIL", "REVIEW"} for c in r.checks
        )
    )
    don_p, don_w, _ = repo_bucket({"donate", "donate_placement"})
    ta_p, ta_w, ta_f = repo_bucket({"technology_audit"})
    # Include version_drift:* and version_catalog
    ver_review = sum(
        1
        for r in results
        if any(
            c.check.startswith("version") and c.status in {"REVIEW", "WARN", "FAIL"}
            for c in r.checks
        )
    )
    vp = len(results) - ver_review
    vw = ver_review
    vf = 0
    secp, secw, _ = repo_bucket({"secrets"})
    shot_p = shot_w = shot_f = shot_na = 0
    for r in results:
        sts = {c.status for c in r.checks if c.check == "screenshots"}
        if "FAIL" in sts:
            shot_f += 1
        elif "WARN" in sts:
            shot_w += 1
        elif "PASS" in sts:
            shot_p += 1
        else:
            shot_na += 1

    lines = [
        "PHASE 2 RESULT",
        "==============",
        "",
        f"Repositories scanned: {len(results)}",
        "",
        "README:",
        f"  PASS: {sp}",
        f"  WARN: {sw}",
        f"  FAIL: {sf}",
        "",
        "Links:",
        f"  PASS: {lp}",
        f"  WARN: {lw}",
        f"  FAIL: {lf}",
        "",
        "Assets:",
        f"  PASS: {ap}",
        f"  WARN: {aw}",
        f"  FAIL: {af}",
        "",
        "Screenshots:",
        f"  PASS: {shot_p}",
        f"  WARN: {shot_w}",
        f"  FAIL: {shot_f}",
        f"  N/A: {shot_na}",
        "",
        "License:",
        f"  PASS: {lic_pass}",
        f"  REVIEW: {lic_review}",
        "",
        "Donate:",
        f"  PASS: {don_p}",
        f"  REVIEW: {don_w}",
        "",
        "Technology-Audit:",
        f"  PASS: {ta_p}",
        f"  REVIEW: {ta_w + ta_f}",
        "",
        "Version:",
        f"  PASS: {vp}",
        f"  REVIEW: {vw + vf}",
        "",
        "Potential secrets:",
        f"  PASS: {secp}",
        f"  REVIEW: {secw}",
        "",
        "Overall:",
        f"  {overall_from_results(results)}",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ESP32 family README quality audit")
    parser.add_argument(
        "--workspace",
        type=Path,
        default=None,
        help="Path to esphub directory (contains ESP32.esp-hub, nodes/, …)",
    )
    parser.add_argument(
        "--check-remote",
        action="store_true",
        help="Optionally HEAD/GET github.com and paypal links",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output directory for REPORT.md and readme-audit.json",
    )
    parser.add_argument(
        "--json-stdout",
        action="store_true",
        help="Print JSON to stdout instead of PHASE 2 RESULT",
    )
    args = parser.parse_args(argv)

    catalog = load_catalog()
    esphub, projects = resolve_workspace(args.workspace)
    audit_projects = projects / "technology-audit" / "projects"
    if not audit_projects.is_dir():
        audit_projects = None

    out_dir = args.out_dir or (hub_root() / "docs" / "readme-audit")
    out_dir.mkdir(parents=True, exist_ok=True)

    results: list[RepoResult] = []
    missing: list[str] = []
    for entry in catalog["repos"]:
        path = resolve_repo_path(entry, esphub, projects)
        if path is None:
            missing.append(entry["id"])
            r = RepoResult(
                repository=entry["id"],
                class_name=entry["class"],
                path="",
                readme=False,
                special_cases=list(entry.get("special_cases") or []),
            )
            r.add(Finding("path", "FAIL", "Repository path not found for catalog layout"))
            r.finalize()
            results.append(r)
            continue
        results.append(
            audit_repo(entry, path, catalog, audit_projects, args.check_remote)
        )

    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload = {
        "generated_at": generated_at,
        "design_doc": catalog.get("design_doc"),
        "family_donate_url": catalog.get("family_donate_url"),
        "workspace": {"esphub": str(esphub), "projects": str(projects)},
        "repositories": [r.to_dict() for r in results],
        "overall": overall_from_results(results),
        "missing_paths": missing,
    }
    json_path = out_dir / "readme-audit.json"
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report = render_report(results, catalog, generated_at)
    (out_dir / "REPORT.md").write_text(report, encoding="utf-8")

    if args.json_stdout:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(phase2_result_block(results))
        print()
        print(f"Wrote {json_path}")
        print(f"Wrote {out_dir / 'REPORT.md'}")
        if missing:
            print("Missing paths:", ", ".join(missing), file=sys.stderr)

    return 1 if overall_from_results(results) == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
