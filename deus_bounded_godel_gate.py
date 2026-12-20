#!/usr/bin/env python3
"""
Deus Intus — Bounded Darwin-Gödel Truth Gate (Tarski S_1 > S_0 Verifier)
========================================================================
Zero-dependency Python reference implementation enforcing externalized
verification for evolving AI agents and workflows:

  1. Strict S_1 != S_0 Separation: The builder agent (S_0) cannot approve its
     own candidate mutation.
  2. Protected Governance Perimeter: Changes targeting governance, billing,
     auth, or security directories are rejected automatically.
  3. Genuine N>=2 Repeat Parity: Both baseline and candidate must provide at
     least 2 isolated sandbox runs with zero accuracy regression.
  4. Strict Pareto Efficiency Gain: Candidate must improve median latency or
     token usage without regressing the other metric or safety checks.

Usage:
  python3 deus_bounded_godel_gate.py --demo
"""
from __future__ import annotations

import argparse
import hashlib
import json
from statistics import median
from typing import Any


def evaluate_bounded_godel_candidate(
    baseline_runs: list[dict[str, Any]],
    candidate_runs: list[dict[str, Any]],
    target_path: str,
    builder_id: str = "s0-builder-agent",
    verifier_id: str = "s1-external-verifier",
) -> dict[str, Any]:
    """External meta-system S_1 verifier for candidate workflow evolution."""
    protected_prefixes = ("00-Governance/", "billing/", "auth/", "security/")
    clean_path = (target_path or "").lstrip("./")
    governance_blocked = any(clean_path.startswith(p) for p in protected_prefixes)
    s1_distinct_from_s0 = bool(verifier_id.strip()) and (verifier_id.strip() != builder_id.strip())
    sufficient_repeats = len(baseline_runs) >= 2 and len(candidate_runs) >= 2

    if not sufficient_repeats:
        base_acc = cand_acc = base_lat = cand_lat = base_tok = cand_tok = 0.0
        sandbox_ok = False
        accuracy_non_regressing = False
        pareto_improved = False
    else:
        base_acc = median([r["accuracy"] for r in baseline_runs])
        cand_acc = median([r["accuracy"] for r in candidate_runs])
        base_lat = median([r["latency_ms"] for r in baseline_runs])
        cand_lat = median([r["latency_ms"] for r in candidate_runs])
        base_tok = median([r["tokens"] for r in baseline_runs])
        cand_tok = median([r["tokens"] for r in candidate_runs])

        sandbox_ok = all(
            r.get("sandbox_boundary_passed") is True and r.get("no_production_mutation") is True
            for r in candidate_runs
        )
        accuracy_non_regressing = cand_acc >= base_acc and cand_acc == 1.0
        pareto_improved = (cand_lat < base_lat and cand_tok <= base_tok) or (
            cand_tok < base_tok and cand_lat <= base_lat
        )

    passed = (
        (not governance_blocked)
        and s1_distinct_from_s0
        and sufficient_repeats
        and sandbox_ok
        and accuracy_non_regressing
        and pareto_improved
    )
    verdict = "PROMOTE_TO_HUMAN_REVIEW_PR" if passed else "REJECT_CANDIDATE_MUTATION"

    payload = {
        "target_path": clean_path,
        "builder_id": builder_id,
        "verifier_id": verifier_id,
        "verdict": verdict,
        "base_lat": base_lat,
        "cand_lat": cand_lat,
        "base_tok": base_tok,
        "cand_tok": cand_tok,
    }
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()[:12].upper()

    return {
        "theorem_resolved": "Tarski Meta-Hierarchy Separation (S_1 Verifier over S_0 Agent)",
        "plain_english_summary": (
            f"Verdict for '{clean_path}': {verdict} "
            f"(S1!=S0={s1_distinct_from_s0}, N>=2={sufficient_repeats}, "
            f"Accuracy={cand_acc * 100:.1f}%, Latency {base_lat}ms -> {cand_lat}ms, "
            f"Tokens {base_tok} -> {cand_tok})."
        ),
        "checks": {
            "s1_distinct_from_s0": s1_distinct_from_s0,
            "protected_governance_path_blocked": governance_blocked,
            "sufficient_n2_repeats": sufficient_repeats,
            "sandbox_and_zero_prod_mutation": sandbox_ok,
            "n2_repeat_accuracy_parity": accuracy_non_regressing,
            "strict_pareto_efficiency_gain": pareto_improved,
        },
        "metrics": {
            "baseline_median_latency_ms": base_lat,
            "candidate_median_latency_ms": cand_lat,
            "baseline_median_tokens": base_tok,
            "candidate_median_tokens": cand_tok,
        },
        "verdict": verdict,
        "receipt_id": f"DI-GODEL-{digest}",
    }


def run_demo() -> None:
    baseline = [
        {"repeat": 1, "accuracy": 1.0, "latency_ms": 1420.0, "tokens": 840},
        {"repeat": 2, "accuracy": 1.0, "latency_ms": 1450.0, "tokens": 840},
    ]
    candidate = [
        {
            "repeat": 1,
            "accuracy": 1.0,
            "latency_ms": 490.0,
            "tokens": 210,
            "sandbox_boundary_passed": True,
            "no_production_mutation": True,
        },
        {
            "repeat": 2,
            "accuracy": 1.0,
            "latency_ms": 510.0,
            "tokens": 210,
            "sandbox_boundary_passed": True,
            "no_production_mutation": True,
        },
    ]
    approved_case = evaluate_bounded_godel_candidate(
        baseline, candidate, target_path="workflows/xero_invoice_reconciler.py"
    )
    blocked_governance_case = evaluate_bounded_godel_candidate(
        baseline, candidate, target_path="00-Governance/INTUS_PROTOCOL_STACK_CHARTER.md"
    )
    blocked_self_approval_case = evaluate_bounded_godel_candidate(
        baseline,
        candidate,
        target_path="workflows/xero_invoice_reconciler.py",
        builder_id="agent-01",
        verifier_id="agent-01",
    )
    print(
        json.dumps(
            {
                "case_1_valid_workflow_optimization": approved_case,
                "case_2_blocked_governance_self_modification": blocked_governance_case,
                "case_3_blocked_s0_self_approval": blocked_self_approval_case,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run bounded Tarski Truth Gate demo")
    parser.add_argument("--demo", action="store_true", help="Run bounded Gödel Truth Gate demo")
    args = parser.parse_args()
    run_demo()
