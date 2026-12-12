"""Classify synthetic bid audit traces. No network, API clients or credentials."""
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import sys

BASEDIR = Path(__file__).resolve().parent

def instant(value):
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if dt.utcoffset() is None:
        raise ValueError('offset required')
    return dt

def amount(value):
    d = Decimal(value)
    if not isinstance(value, str) or not d.is_finite() or d <= 0:
        raise ValueError('positive decimal price string required')
    return d

def classify(trace):
    """Return a pre-write test decision or post-attempt evidence label, not an action."""
    a, s, o = (trace[k] for k in ('approval', 'preflight', 'observation'))
    target = trace['target']
    now = instant(s['attempt_at'])
    expiry = instant(a['expires_at'])
    approved_at = instant(a['approved_at'])
    if not approved_at <= now < expiry:
        return 'STOP_EXPIRED_OR_NOT_YET_VALID'
    if not s['write_allowed']:
        return 'STOP_READ_ONLY'
    if target['mode'] != 'MANUAL_MAX_CPT' or s['live_mode'] != 'MANUAL_MAX_CPT':
        return 'STOP_UNSUPPORTED_MODE'
    if a['target_id'] != target['id'] or a['revision'] != trace['revision']:
        return 'STOP_APPROVAL_MISMATCH'
    if a['currency'] != target['currency'] or a['currency'] != s['currency']:
        return 'STOP_APPROVAL_MISMATCH'
    if sorted(target['markets']) != sorted(s['markets']):
        return 'STOP_SCOPE_CHANGED'
    if s['prior_intent_reserved']:
        return 'NO_NEW_COMMAND'
    current, baseline, price, payload = map(
        amount, (s['live_bid'], trace['baseline'], a['approved_amount'], s['payload_amount'])
    )
    if current != baseline:
        return 'STOP_STALE_BASELINE'
    if price != payload:
        return 'STOP_APPROVAL_MISMATCH'
    if (price - current) / current > Decimal('0.15'):
        return 'STOP_SAMPLE_PRICE_RULE'

    comparable = o['read_target_id'] == target['id'] and o['read_currency'] == target['currency']
    match = comparable and o['read_bid'] is not None and amount(o['read_bid']) == price
    if o['response'] == 'SIMULATED_SUCCESS' and o['correlated'] is True and match:
        return 'VERIFIED_IN_FIXTURE'
    if match:
        return 'TARGET_VALUE_SEEN_ORIGIN_UNVERIFIED'
    return 'OUTCOME_UNRESOLVED'

def main():
    traces = json.loads((BASEDIR / 'synthetic-traces_R3.json').read_text(encoding='utf-8'))
    with (BASEDIR / 'expected-outcomes_R3.csv').open(encoding='utf-8', newline='') as f:
        expected = {row['case']: row['expected'] for row in csv.DictReader(f)}
    if len(traces) != len(expected) or {t['case'] for t in traces} != set(expected):
        raise ValueError('fixture inventory disagrees with the case plan')
    passes = 0
    print('case,actual,expected,match')
    for row in traces:
        try:
            actual = classify(row)
        except (KeyError, TypeError, ValueError, InvalidOperation):
            actual = 'INVALID_FIXTURE'
        ok = actual == expected[row['case']]
        passes += ok
        print(f"{row['case']},{actual},{expected[row['case']]},{'PASS' if ok else 'FAIL'}")
    print(f'LOCAL SYNTHETIC FIXTURES ONLY: {passes}/{len(traces)} matched.')
    return int(passes != len(traces))

if __name__ == '__main__':
    sys.exit(main())
