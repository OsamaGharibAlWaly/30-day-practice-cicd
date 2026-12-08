#!/usr/bin/env python3
"""Diff Trivy image scans: fail only on new HIGH/CRITICAL CVEs vs the baseline image."""

from __future__ import annotations

import json
import sys
from pathlib import Path

GATING = {"HIGH", "CRITICAL"}


def load(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    vulns = []
    for result in data.get("Results") or []:
        for vuln in result.get("Vulnerabilities") or []:
            vulns.append(vuln)
    return vulns


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: trivy_diff.py <candidate.json> <baseline.json>", file=sys.stderr)
        return 2

    candidate, baseline = load(Path(sys.argv[1])), load(Path(sys.argv[2]))
    baseline_ids = {v.get("VulnerabilityID") for v in baseline}
    new = [v for v in candidate if v.get("VulnerabilityID") not in baseline_ids]
    gating = [v for v in new if v.get("Severity") in GATING]

    print(f"candidate CVEs: {len(candidate)} | baseline CVEs: {len(baseline)} | new: {len(new)}")
    for vuln in new:
        print(
            f"  NEW {vuln.get('Severity'):8} {vuln.get('VulnerabilityID')} "
            f"{vuln.get('PkgName')} {vuln.get('InstalledVersion')} -> {vuln.get('FixedVersion') or 'no fix'}"
        )

    if gating:
        print(f"FAIL: {len(gating)} new HIGH/CRITICAL CVE(s) vs baseline", file=sys.stderr)
        return 1

    print("OK: no new HIGH/CRITICAL CVEs vs baseline")
    return 0


if __name__ == "__main__":
    sys.exit(main())
