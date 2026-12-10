"""Generate a blocked, synthetic-only review-record scaffold; never approve a release."""
import argparse
from datetime import date
import json
import sys

if __package__:
    from .guardian_gate import required_checks
else:
    from guardian_gate import required_checks


def prepare_record(artifact, revision, audience, author, checked_at, *, profile='education', ai_used=True):
    for field in (artifact, revision, author):
        if not isinstance(field, str) or not field.strip() or len(field) > 300 or any(ord(c) < 32 or ord(c) == 127 for c in field):
            raise ValueError('invalid scope field')
    if audience not in ('teacher', 'student', 'family', 'colleague', 'public'):
        raise ValueError('invalid audience')
    if audience in ('student', 'family') and profile != 'education':
        raise ValueError('education profile required for students and families')
    if not isinstance(checked_at, str) or date.fromisoformat(checked_at).isoformat() != checked_at:
        raise ValueError('date must be ISO YYYY-MM-DD')
    checks = [dict(id=code, domain=domain, criterion=code.replace('-', ' '),
                   status='unverified', method='manual' if manual else 'source', revision=revision,
                   evidence=[], reason='No evidence collected; scaffold only.', owner='unassigned',
                   next_action='Inspect exact artifact and record actual evidence privately.')
              for code, domain, manual in required_checks(profile, ai_used)]
    return dict(version=1, synthetic=True, scope=dict(artifact=artifact, revision=revision,
                audience=audience, author=author, included=['Scaffold only; define verified scope.'],
                excluded=['No actual inspection or approval performed.']), checked_at=checked_at, checks=checks,
                review=dict(reviewer=None, independent=False, revision=revision, status='unverified',
                            evidence=[], reason='Independent review not performed.'))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    for field in ('artifact', 'revision', 'author', 'checked-at'):
        p.add_argument('--'+field, required=True)
    p.add_argument('--audience', required=True, choices=('teacher', 'student', 'family', 'colleague', 'public'))
    p.add_argument('--profile', choices=('education', 'general'), default='education')
    p.add_argument('--ai-used', choices=('yes','no'), default='yes')
    a = p.parse_args(argv)
    try:
        record = prepare_record(a.artifact, a.revision, a.audience, a.author, a.checked_at,
                                profile=a.profile, ai_used=a.ai_used == 'yes')
    except (ValueError, TypeError):
        print('ERROR: invalid scaffold scope; inspect privately.', file=sys.stderr)
        return 2
    print(json.dumps(record, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
