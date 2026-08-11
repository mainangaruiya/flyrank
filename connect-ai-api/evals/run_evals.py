#!/usr/bin/env python3
"""
Eval runner for the /enrich endpoint.

Reads evals/cases.json, sends each case to POST /enrich, and scores the
results against the expected labels.

Usage:
    python run_evals.py [--base-url http://localhost:8000]

Scoring per case:
  - category:      exact match (or acceptable alternative)  → 1 point
  - quality_flags: all required flags present               → 1 point
  - confidence:    within expected range                    → 1 point
  Total possible:  3 points per case, 24 points overall.

Exit code 0 if all cases pass, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    import httpx
except ImportError:
    print("ERROR: httpx is required. Install with: pip install httpx")
    sys.exit(1)

CASES_FILE = Path(__file__).resolve().parent / "cases.json"


def load_cases() -> list[dict]:
    with open(CASES_FILE, encoding="utf-8") as f:
        return json.load(f)


def score_case(case: dict, actual: dict) -> tuple[int, int, list[str]]:
    """
    Score a single case.  Returns (points_earned, points_possible, notes).
    """
    expected = case["expected"]
    points = 0
    possible = 0
    notes: list[str] = []

    # ── Category match ──────────────────────────────────────────────────
    possible += 1
    acceptable = {expected["category"]}
    if "category_also_acceptable" in expected:
        acceptable.update(expected["category_also_acceptable"])

    if actual.get("category") in acceptable:
        points += 1
    else:
        notes.append(
            f"category: expected one of {sorted(acceptable)}, "
            f"got '{actual.get('category')}'"
        )

    # ── Quality flags ───────────────────────────────────────────────────
    possible += 1
    required_flags = set(expected.get("quality_flags_must_include", []))
    actual_flags = set(actual.get("quality_flags", []))

    if required_flags <= actual_flags:
        points += 1
    else:
        missing = required_flags - actual_flags
        notes.append(f"quality_flags: missing required {sorted(missing)}")

    # ── Confidence range ────────────────────────────────────────────────
    possible += 1
    confidence = actual.get("confidence", -1)
    conf_ok = True

    if "confidence_min" in expected and confidence < expected["confidence_min"]:
        conf_ok = False
        notes.append(
            f"confidence: {confidence:.2f} < min {expected['confidence_min']}"
        )
    if "confidence_max" in expected and confidence > expected["confidence_max"]:
        conf_ok = False
        notes.append(
            f"confidence: {confidence:.2f} > max {expected['confidence_max']}"
        )
    if conf_ok:
        points += 1

    return points, possible, notes


def main() -> None:
    parser = argparse.ArgumentParser(description="Run /enrich eval cases")
    parser.add_argument(
        "--base-url",
        default="http://localhost:8000",
        help="Base URL of the running FastAPI server",
    )
    args = parser.parse_args()

    cases = load_cases()
    total_points = 0
    total_possible = 0
    all_passed = True

    print(f"\n{'='*70}")
    print(f"  /enrich Eval Runner — {len(cases)} cases")
    print(f"  Target: {args.base_url}/enrich")
    print(f"{'='*70}\n")

    client = httpx.Client(base_url=args.base_url, timeout=60)

    for i, case in enumerate(cases, 1):
        case_id = case["id"]
        desc = case["description"]
        print(f"[{i}/{len(cases)}] {case_id}")
        print(f"       {desc}")

        try:
            resp = client.post("/enrich", json=case["input"])
        except httpx.RequestError as exc:
            print(f"  ❌ REQUEST ERROR: {exc}\n")
            all_passed = False
            total_possible += 3
            continue

        if resp.status_code != 200:
            print(f"  ❌ HTTP {resp.status_code}: {resp.text[:200]}\n")
            all_passed = False
            total_possible += 3
            continue

        actual = resp.json()
        earned, possible, notes = score_case(case, actual)
        total_points += earned
        total_possible += possible

        status = "✅" if earned == possible else "⚠️"
        if earned < possible:
            all_passed = False

        print(f"  {status} Score: {earned}/{possible}")
        print(f"       → category={actual.get('category')}, "
              f"confidence={actual.get('confidence')}, "
              f"flags={actual.get('quality_flags')}")
        if notes:
            for note in notes:
                print(f"       ⚠  {note}")
        print()

    # ── Summary ─────────────────────────────────────────────────────────
    pct = (total_points / total_possible * 100) if total_possible > 0 else 0
    print(f"{'='*70}")
    print(f"  MATCH SCORE: {total_points}/{total_possible} ({pct:.0f}%)")
    print(f"{'='*70}\n")

    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
