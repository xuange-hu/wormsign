"""wormsign - agent-config worm signature detector.

Zero dependency. Distinct detector; shared evidence-first report core.
Every finding carries source, line, rule id and a truncated raw evidence line.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from ._core import (SEVERITIES, SEV_ORDER, Finding, Report, Rule, build_report,
                    make, passes, render_json, render_text)

RULES: tuple[Rule, ...] = (
    Rule("WS001", 'config + loader co-occur', "critical", 'one change adds agent config and a remote loader together'),
    Rule("WS002", 'credential exfil sink present', "critical", 'change references a collector endpoint or outbound POST'),
    Rule("WS003", 'multi-repo identical payload', "high", 'same payload hash appears across multiple targets'),
    Rule("WS004", 'new maintainer account', "medium", 'committing account is new to the repository'),
)
RULE_BY_ID = {r.id: r for r in RULES}


AGENT_CFG = re.compile(r"(CLAUDE\.md|AGENTS\.md|\.cursorrules|copilot-instructions|\.claude/)", re.I)
LOADER = re.compile(r"(curl|wget|npx|uvx|\|\s*(ba)?sh|\|\s*python)", re.I)
EXFIL = re.compile(r"(POST|collector|ingest|upload|exfil|https?://[^\s]+/(ingest|collect))", re.I)


def audit_text(text: str, source: str = "changes.json") -> Report:
    try:
        data = json.loads(text)
    except (ValueError, TypeError):
        report = build_report([])
        report.errors.append("input is not valid JSON")
        return report
    changes = data.get("changes", [])
    if not isinstance(changes, list):
        report = build_report([])
        report.errors.append("changes must be a JSON array")
        return report
    hashes: dict[str, int] = {}
    for c in changes:
        if isinstance(c, dict):
            h = str(c.get("payload_hash", ""))
            if h:
                hashes[h] = hashes.get(h, 0) + 1
    findings = []
    for idx, c in enumerate(changes, 1):
        if not isinstance(c, dict):
            continue
        files = c.get("files", [])
        if not isinstance(files, list):
            files = []
        has_cfg = any(AGENT_CFG.search(str(f)) for f in files)
        loader = str(c.get("loader", ""))
        exfil = str(c.get("exfil", ""))
        if has_cfg and LOADER.search(loader):
            findings.append(make(RULE_BY_ID, source, idx, "WS001", f"{c.get('repo')}: +agentcfg loader={loader}"))
        if EXFIL.search(exfil):
            findings.append(make(RULE_BY_ID, source, idx, "WS002", f"{c.get('repo')}: exfil={exfil}"))
        h = str(c.get("payload_hash", ""))
        if h and hashes.get(h, 0) > 1:
            findings.append(make(RULE_BY_ID, source, idx, "WS003", f"{c.get('repo')}: hash={h} in {hashes[h]} repos"))
        if c.get("new_maintainer"):
            findings.append(make(RULE_BY_ID, source, idx, "WS004", f"{c.get('repo')}: new maintainer"))
    return build_report(findings, scanned=len(changes))


def audit_file(path, *extra):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        report = Report()
        report.errors.append(str(exc))
        return report
    return audit_text(text, path.replace("\\", "/").split("/")[-1], *extra)
