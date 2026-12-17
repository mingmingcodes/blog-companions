import copy
import json
import unittest

from check_lead_trace import HERE, evaluate


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((HERE / "case-plan.json").read_text())
        self.trace = [json.loads(line) for line in (HERE / "simulated-trace.jsonl").read_text().splitlines()]

    def failed(self, build, trace=None):
        return {r["case_id"]: r for r in evaluate(self.plan, self.trace if trace is None else trace, build)
                if r["result"] == "FAIL"}

    def test_baseline_detects_false_positive_duplicate_and_missing_dispatch(self):
        self.assertEqual(set(self.failed("before")), {"T01", "T04", "T06"})

    def test_candidate_fixture_covers_every_phase(self):
        rows = evaluate(self.plan, self.trace, "candidate")
        self.assertEqual(len(rows), 7)
        self.assertFalse(self.failed("candidate"))

    def test_different_products_for_one_confirmed_lead_are_not_duplicates(self):
        row = next(r for r in evaluate(self.plan, self.trace, "candidate") if r["case_id"] == "T03")
        self.assertEqual((row["crm"], row["ga4_logical_dispatches"], row["ads_web_logical_dispatches"]), (1, 1, 1))
        self.assertEqual(row["result"], "PASS")

    def test_right_counts_with_a_wrong_lead_id_are_rejected(self):
        trace = copy.deepcopy(self.trace)
        row = next(r for r in trace if r["build"] == "candidate" and r["case_id"] == "T03" and r["kind"] == "dispatch")
        row["lead_id"] = "DEMO-WRONG"
        self.assertIn("DISPATCH_WITHOUT_MATCHING_SUCCESS", self.failed("candidate", trace)["T03"]["issues"])

    def test_unexpected_import_route_is_rejected_even_when_direct_route_is_correct(self):
        trace = copy.deepcopy(self.trace)
        trace.append({"build": "candidate", "case_id": "T03", "sequence": 99,
                      "kind": "dispatch", "signal": "Ads.test/RFQ_import", "lead_id": "DEMO-03"})
        self.assertIn("RFQ_import: expected 0, observed 1", self.failed("candidate", trace)["T03"]["issues"])

    def test_zero_expected_counts_cannot_pass_without_a_trace(self):
        trace = [r for r in self.trace if not (r["build"] == "candidate" and r["case_id"] == "T02")]
        self.assertIn("TRACE_MISSING", self.failed("candidate", trace)["T02"]["issues"])

    def test_basic_mode_refuses_dispatch_after_denied_state(self):
        trace = copy.deepcopy(self.trace)
        trace.append({"build": "candidate", "case_id": "T05a", "sequence": 99,
                      "kind": "dispatch", "signal": "GA4.test/generate_lead", "lead_id": "DEMO-05a"})
        self.assertIn("DISPATCH_UNDER_DENIED_BASIC_POLICY", self.failed("candidate", trace)["T05a"]["issues"])

    def test_grant_must_precede_dispatch_even_if_counts_match(self):
        trace = copy.deepcopy(self.trace)
        r = next(r for r in trace if r["build"] == "candidate" and r["case_id"] == "T05b" and r["signal"] == "consent_updated_granted")
        r["signal"] = "consent_rejected"
        self.assertIn("DISPATCH_UNDER_DENIED_BASIC_POLICY", self.failed("candidate", trace)["T05b"]["issues"])

    def test_retry_with_same_accepted_id_is_not_a_second_accepted_record(self):
        trace = copy.deepcopy(self.trace)
        trace.append({"build": "candidate", "case_id": "T04", "sequence": 99,
                      "kind": "crm", "signal": "lead_created", "lead_id": "DEMO-04"})
        self.assertIn("CRM_LEAD_DUPLICATE", self.failed("candidate", trace)["T04"]["issues"])

    def test_unknown_signal_cannot_be_silently_ignored(self):
        trace = copy.deepcopy(self.trace)
        trace[0]["signal"] = "not_in_the_fixture_contract"
        with self.assertRaises(ValueError):
            evaluate(self.plan, trace, "before")
