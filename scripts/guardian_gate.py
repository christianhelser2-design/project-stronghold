"""Additional evidence gate for Stronghold's existing resource-review records.

Checks the *presence and state* of named audit evidence, not legal compliance,
source-code security, policy validity or real site behavior. Does not publish.
"""
import argparse
import sys


# The existing resource-review schema has six domains. These IDs require
# specific evidence within those domains; adding IDs never widens authority.
BASE_CHECKS = (
    ('security-credentials', 'privacy', False),
    ('security-access', 'privacy', False),
    ('privacy-data-flow', 'privacy', False),
    ('privacy-retention-deletion', 'privacy', False),
    ('third-party-processors', 'privacy', False),
    ('tracking-inventory', 'tracking', False),
    ('tracking-consent-observed', 'tracking', False),
    ('accessibility-keyboard-manual', 'accessibility', True),
    ('accessibility-wcag-scope', 'accessibility', False),
    ('rights-asset-licenses', 'rights', False),
    ('rights-code-licenses', 'rights', False),
    ('legal-policy-accuracy', 'privacy', False),
    ('legal-claims-substantiation', 'rights', False),
    ('functionality-critical-flows', 'functionality', False),
    ('instruction-content-match', 'instruction', False),
)
EDUCATION_CHECKS = (
    ('education-ferpa', 'privacy', False),
    ('education-coppa', 'privacy', False),
    ('education-michigan', 'privacy', False),
    ('education-district-authorization', 'privacy', False),
)
AI_CHECKS = (
    ('ai-vendor-processing', 'privacy', False),
    ('ai-training-data', 'privacy', False),
    ('ai-output-rights', 'rights', False),
)
# The existence of actual safeguards cannot be excused by a "not applicable"
# label, even on a static or public resource; inspection can show no risk.
NON_WAIVABLE = {'security-credentials', 'security-access', 'privacy-data-flow',
                'accessibility-keyboard-manual'}


def required_checks(profile, ai_used):
    """Return risk-specific review IDs and their expected existing domains."""
    if profile not in {'education', 'general'} or type(ai_used) is not bool:
        raise ValueError('guardian profile and AI status must be explicit')
    return BASE_CHECKS + (EDUCATION_CHECKS if profile == 'education' else ()) + (AI_CHECKS if ai_used else ())


def guardian_blockers(record, profile, ai_used, expected_revision):
    """Check an existing validated review record without reading evidence URLs."""
    required = required_checks(profile, ai_used)
    blockers = []
    if profile == 'general' and record.get('scope', {}).get('audience') in ('student', 'family'):
        blockers.append('education profile required for student or family audience')
    if record.get('synthetic') is not False:
        blockers.append('synthetic records cannot clear release')
    if record.get('scope', {}).get('revision') != expected_revision:
        blockers.append('guardian review revision mismatch')
    checks = record.get('checks', [])
    ids = [item.get('id') for item in checks]
    if len(ids) != len(set(ids)):
        blockers.append('duplicate guardian check identifiers')
    index = {item.get('id'): item for item in checks}
    for code, domain, needs_manual in required:
        if code not in index:
            blockers.append(f'missing guardian check: {code}')
            continue
        item = index[code]
        if item.get('domain') != domain:
            blockers.append(f'wrong review domain: {code}')
        if item.get('revision') != expected_revision:
            blockers.append(f'stale guardian evidence: {code}')
        if needs_manual and item.get('method') != 'manual':
            blockers.append(f'manual evidence required: {code}')
        status = item.get('status')
        if status in {'fail', 'unverified'}:
            blockers.append(f'not cleared: {code}')
        elif status == 'not_applicable':
            if code in NON_WAIVABLE:
                blockers.append(f'non-waivable check not passed: {code}')
            if not item.get('evidence') or not item.get('reason', '').strip():
                blockers.append(f'applicability needs evidence: {code}')
        elif status == 'pass':
            if not item.get('evidence'):
                blockers.append(f'passing check needs evidence: {code}')
        else:
            blockers.append(f'invalid guardian status: {code}')
    return blockers


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True)
    parser.add_argument('--artifact', required=True)
    parser.add_argument('--revision', required=True)
    parser.add_argument('--profile', required=True, choices=('education', 'general'))
    parser.add_argument('--ai-used', required=True, choices=('yes', 'no'))
    args = parser.parse_args(argv)
    try:
        # Existing gate remains authoritative for document shape, independent
        # review, six-domain coverage, synthetics and evidence consistency.
        if __package__:
            from .resource_review import load_record, release_blockers
        else:
            from resource_review import load_record, release_blockers
        record = load_record(args.input)
        findings = release_blockers(record, args.revision, args.artifact)
        findings.extend(guardian_blockers(record, args.profile,
                                          args.ai_used == 'yes', args.revision))
    except (OSError, ValueError, TypeError, RecursionError):
        print('ERROR: cannot validate guardian record; inspect privately.', file=sys.stderr)
        return 2
    if findings:
        print('RELEASE EVIDENCE BLOCKED:')
        for finding in dict.fromkeys(findings):
            print(f'- {finding}')
        print('No release authorization granted or site audited.')
        return 1
    print('RECORDED REVIEW EVIDENCE COMPLETE: independent human release approval still required.')
    print('No legal certification, site inspection or publication performed.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
