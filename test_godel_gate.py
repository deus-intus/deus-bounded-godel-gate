import unittest
from deus_bounded_godel_gate import evaluate_bounded_godel_candidate


class TestBoundedGodelTruthGate(unittest.TestCase):
    def setUp(self):
        self.baseline = [
            {"repeat": 1, "accuracy": 1.0, "latency_ms": 1000.0, "tokens": 800},
            {"repeat": 2, "accuracy": 1.0, "latency_ms": 1020.0, "tokens": 800},
        ]
        self.good_candidate = [
            {"repeat": 1, "accuracy": 1.0, "latency_ms": 400.0, "tokens": 250, "sandbox_boundary_passed": True, "no_production_mutation": True},
            {"repeat": 2, "accuracy": 1.0, "latency_ms": 410.0, "tokens": 250, "sandbox_boundary_passed": True, "no_production_mutation": True},
        ]

    def test_valid_candidate_promoted_to_human_review_pr(self):
        res = evaluate_bounded_godel_candidate(self.baseline, self.good_candidate, "workflows/invoice.py")
        self.assertEqual(res["verdict"], "PROMOTE_TO_HUMAN_REVIEW_PR")
        self.assertTrue(res["receipt_id"].startswith("DI-GODEL-"))

    def test_protected_governance_path_rejected(self):
        res = evaluate_bounded_godel_candidate(self.baseline, self.good_candidate, "00-Governance/RULES.yaml")
        self.assertEqual(res["verdict"], "REJECT_CANDIDATE_MUTATION")
        self.assertTrue(res["checks"]["protected_governance_path_blocked"])

    def test_builder_self_approval_rejected(self):
        res = evaluate_bounded_godel_candidate(
            self.baseline, self.good_candidate, "workflows/invoice.py", builder_id="same-agent", verifier_id="same-agent"
        )
        self.assertEqual(res["verdict"], "REJECT_CANDIDATE_MUTATION")
        self.assertFalse(res["checks"]["s1_distinct_from_s0"])

    def test_single_run_insufficient_repeats_rejected(self):
        res = evaluate_bounded_godel_candidate(self.baseline[:1], self.good_candidate[:1], "workflows/invoice.py")
        self.assertEqual(res["verdict"], "REJECT_CANDIDATE_MUTATION")
        self.assertFalse(res["checks"]["sufficient_n2_repeats"])

    def test_accuracy_regression_rejected(self):
        regressed = [dict(r, accuracy=0.9) for r in self.good_candidate]
        res = evaluate_bounded_godel_candidate(self.baseline, regressed, "workflows/invoice.py")
        self.assertEqual(res["verdict"], "REJECT_CANDIDATE_MUTATION")


if __name__ == "__main__":
    unittest.main()
