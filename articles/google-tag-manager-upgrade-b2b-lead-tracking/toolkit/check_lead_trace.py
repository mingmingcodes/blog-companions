"""Check a local teaching trace against an independent plan. No network, no credentials."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
EVENT = "rfq_submit_success"
KNOWN_SIGNALS = {
    "event": {EVENT},
    "crm": {"lead_created"},
    "dispatch": {"GA4.test/generate_lead", "Ads.test/RFQ_web", "Ads.test/RFQ_import"},
    "context": {"gtm.init", "gtag.config", "form_invalid", "click_one", "click_two",
                "consent_default_denied", "consent_rejected", "consent_updated_granted",
                "redirect_150ms", "ga4_not_observed_before_unload"},
}


def evaluate(plan, trace, build):
    # The plan is written ahead of the traces. Counts are per phase and per configured
    # destination/event or conversion action; none are HTTP requests or Google reports.
    expected_cases = {case["case_id"]: case for case in plan["cases"]}
    if len(expected_cases) != len(plan["cases"]):
        raise ValueError("Duplicate case IDs in plan")
    grouped = defaultdict(list)
    for item in trace:
        if item["build"] != build:
            continue
        case_id = item["case_id"]
        if case_id not in expected_cases:
            raise ValueError(f"Unknown case: {case_id}")
        if item["signal"] not in KNOWN_SIGNALS.get(item["kind"], set()):
            raise ValueError(f"Unexpected kind/signal: {case_id}")
        grouped[case_id].append(item)

    results = []
    for case_id, case in expected_cases.items():
        rows = grouped[case_id]
        actual = Counter(row["signal"] for row in rows if row["kind"] != "context")
        expected = case["expected"]
        issues = []
        if not rows:
            issues.append("TRACE_MISSING")
        if len({row["sequence"] for row in rows}) != len(rows):
            issues.append("TRACE_SEQUENCE_DUPLICATE")
        if [row["sequence"] for row in rows] != sorted(row["sequence"] for row in rows):
            issues.append("TRACE_SEQUENCE_OUT_OF_ORDER")

        # Count and identity checks are separate: two dispatches can add up correctly
        # and still refer to a different action or the wrong business lead.
        for signal in sorted(set(actual) | set(expected)):
            wanted, seen = expected.get(signal, 0), actual[signal]
            if seen != wanted:
                issues.append(f"{signal}: expected {wanted}, observed {seen}")

        confirmed = set()
        signalled = set()
        consent = "denied" if case["basic_consent_control"] else "granted"
        for row in rows:
            signal, kind, lead = row["signal"], row["kind"], row.get("lead_id")
            if signal == "consent_default_denied" or signal == "consent_rejected":
                consent = "denied"
            elif signal == "consent_updated_granted":
                consent = "granted"
            if kind == "crm":
                if lead != case["expected_lead_id"] or not lead:
                    issues.append("CRM_LEAD_ID_UNEXPECTED")
                if lead in confirmed:
                    issues.append("CRM_LEAD_DUPLICATE")
                confirmed.add(lead)
            elif kind == "event":
                if not lead or lead not in confirmed:
                    issues.append("EVENT_WITHOUT_CONFIRMED_LEAD")
                signalled.add(lead)
            elif kind == "dispatch":
                if not lead or lead not in confirmed or lead not in signalled:
                    issues.append("DISPATCH_WITHOUT_MATCHING_SUCCESS")
                if case["basic_consent_control"] and consent != "granted":
                    issues.append("DISPATCH_UNDER_DENIED_BASIC_POLICY")

        results.append({"build": build, "case_id": case_id,
                        "result": "FAIL" if issues else "PASS",
                        "crm": actual["lead_created"], "business_events": actual[EVENT],
                        "ga4_logical_dispatches": actual["GA4.test/generate_lead"],
                        "ads_web_logical_dispatches": actual["Ads.test/RFQ_web"],
                        "ads_import_route_markers": actual["Ads.test/RFQ_import"],
                        "issues": " | ".join(dict.fromkeys(issues))})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=HERE / "case-plan.json")
    parser.add_argument("--trace", type=Path, default=HERE / "simulated-trace.jsonl")
    parser.add_argument("--out", type=Path, help="Optional local path for result CSV")
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    trace = [json.loads(line) for line in args.trace.read_text(encoding="utf-8").splitlines() if line.strip()]
    results = [row for build in plan["builds"] for row in evaluate(plan, trace, build)]
    if args.out:
        with args.out.open("w", encoding="utf-8-sig", newline="") as fp:
            w = csv.DictWriter(fp, fieldnames=list(results[0]))
            w.writeheader()
            w.writerows(results)
    for build in plan["builds"]:
        subset = [r for r in results if r["build"] == build]
        fail = [row["case_id"] for row in subset if row["result"] == "FAIL"]
        print(f"SIMULATION ONLY | {build}: {len(subset)-len(fail)}/{len(subset)} pass; failures: {', '.join(fail) or 'none'}")


if __name__ == "__main__":
    main()
