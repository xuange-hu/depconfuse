"""depconfuse - dependency name confusion and typosquat detector.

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
    Rule("DC001", 'edit-distance-one from protected namespace', "critical", 'package name is one edit away from a protected internal package'),
    Rule("DC002", 'common typosquat candidate', "high", 'package matches a known misspelling of a popular package'),
    Rule("DC003", 'internal-looking package without scope', "medium", 'name looks internal but has no scope or namespace prefix'),
    Rule("DC004", 'homoglyph substitution', "high", 'digits replace visually similar letters in a package name'),
)
RULE_BY_ID = {r.id: r for r in RULES}


PROTECTED = ("acme-core", "acme-internal", "companyauth", "internal-sdk")
COMMON_TYPOS = {"reqeusts": "requests", "lodsh": "lodash", "numpyy": "numpy", "djanga": "django"}
HOMOGLYPHS = (("l", "1"), ("o", "0"), ("i", "1"))


def _distance(a: str, b: str) -> int:
    if len(a) < len(b):
        a, b = b, a
    previous = list(range(len(b) + 1))
    for row, char_a in enumerate(a, 1):
        current = [row]
        for col, char_b in enumerate(b, 1):
            current.append(min(previous[col] + 1, current[col - 1] + 1,
                               previous[col - 1] + (char_a != char_b)))
        previous = current
    return previous[-1]


def audit_text(text: str, source: str = "requirements.txt") -> Report:
    findings = []
    scanned = 0
    for idx, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        scanned += 1
        name = re.split(r"[=<>~!@\s\[]", line, 1)[0].strip()
        lower = name.lower()
        for protected in PROTECTED:
            if lower != protected and _distance(lower, protected) == 1:
                findings.append(make(RULE_BY_ID, source, idx, "DC001",
                                     f"name={name} protected={protected} distance=1"))
                break
        if lower in COMMON_TYPOS:
            findings.append(make(RULE_BY_ID, source, idx, "DC002",
                                 f"name={name} likely={COMMON_TYPOS[lower]}"))
        if ("internal" in lower or "core" in lower or "auth" in lower) and not lower.startswith("@"):
            findings.append(make(RULE_BY_ID, source, idx, "DC003", f"name={name} scope=none"))
        for letter, digit in HOMOGLYPHS:
            if digit in lower and letter not in lower:
                findings.append(make(RULE_BY_ID, source, idx, "DC004",
                                     f"name={name} homoglyph {letter}->{digit}"))
                break
    return build_report(findings, scanned=scanned)


def audit_file(path, *extra):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        report = Report()
        report.errors.append(str(exc))
        return report
    return audit_text(text, path.replace("\\", "/").split("/")[-1], *extra)
