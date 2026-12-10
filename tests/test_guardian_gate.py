"""Synthetic-only unit checks for the additive, fail-closed release checklist."""
from copy import deepcopy
import unittest

from scripts.guardian_gate import required_checks, guardian_blockers


def check(check_id, domain, status='pass', method='manual'):
    return dict(id=check_id, domain=domain, status=status, method=method,
                revision='fictional-1', evidence=['invented audit evidence'],
                reason='invented reason', owner='invented-owner', next_action='none',
                criterion='invented criterion')


def record(profile='education', ai_used=False):
    checks = [check(code, domain, method='manual' if needs_manual else 'source')
              for code, domain, needs_manual in required_checks(profile, ai_used)]
    return {'version': 1, 'synthetic': False, 'scope': {'artifact': 'fictional card',
            'revision': 'fictional-1', 'author':'fictional-author','audience':'student',
            'included':['invented'],'excluded':['invented']},
            'checked_at':'2026-12-09','checks':checks,
            'review':{'reviewer':'fictional independent', 'independent':True,
                      'revision':'fictional-1','status':'pass',
                      'evidence':['invented'], 'reason':'invented'}}


class GuardianTests(unittest.TestCase):
    def test_education_profile_has_coppa_ferpa_michigan_and_authorization(self):
        codes = {code for code, _, _ in required_checks('education', False)}
        self.assertTrue({'education-coppa','education-ferpa','education-michigan',
                         'education-district-authorization'} <= codes)

    def test_complete_fictional_checks_need_no_extra_blockers(self):
        self.assertEqual(guardian_blockers(record(), 'education', False, 'fictional-1'), [])

    def test_missing_education_review_blocks(self):
        x = record()
        x['checks'] = [c for c in x['checks'] if c['id']!='education-coppa']
        self.assertIn('missing guardian check: education-coppa',
                      guardian_blockers(x, 'education', False, 'fictional-1'))

    def test_wrong_domain_does_not_pass(self):
        x=record()
        next(c for c in x['checks'] if c['id']=='security-access')['domain']='tracking'
        self.assertIn('wrong review domain: security-access',
                      guardian_blockers(x,'education',False,'fictional-1'))

    def test_automated_check_cannot_replace_manual_accessibility(self):
        x=record()
        next(c for c in x['checks'] if c['id']=='accessibility-keyboard-manual')['method']='automated'
        self.assertIn('manual evidence required: accessibility-keyboard-manual',
                      guardian_blockers(x,'education',False,'fictional-1'))

    def test_unknown_or_failed_check_blocks(self):
        for status in ('fail','unverified'):
            with self.subTest(status=status):
                x=record()
                next(c for c in x['checks'] if c['id']=='privacy-data-flow')['status']=status
                self.assertIn('not cleared: privacy-data-flow',
                              guardian_blockers(x,'education',False,'fictional-1'))

    def test_not_applicable_cannot_waive_critical_security_checks(self):
        x=record()
        next(c for c in x['checks'] if c['id']=='security-credentials')['status']='not_applicable'
        self.assertIn('non-waivable check not passed: security-credentials',
                      guardian_blockers(x,'education',False,'fictional-1'))

    def test_documented_nonapplicability_on_context_dependent_check(self):
        x=record()
        item=next(c for c in x['checks'] if c['id']=='education-coppa')
        item['status']='not_applicable'
        self.assertEqual(guardian_blockers(x,'education',False,'fictional-1'),[])
        item['evidence']=[]
        self.assertIn('applicability needs evidence: education-coppa',
                      guardian_blockers(x,'education',False,'fictional-1'))

    def test_missing_ai_specific_reviews_block_when_ai_is_used(self):
        x=record(ai_used=False)
        blockers=guardian_blockers(x,'education',True,'fictional-1')
        self.assertIn('missing guardian check: ai-vendor-processing',blockers)

    def test_unexpected_duplicate_ids_block(self):
        x=record()
        x['checks'].append(deepcopy(x['checks'][0]))
        self.assertIn('duplicate guardian check identifiers',
                      guardian_blockers(x,'education',False,'fictional-1'))

    def test_revision_drift_blocks(self):
        x=record()
        self.assertIn('guardian review revision mismatch',
                      guardian_blockers(x,'education',False,'fictional-2'))
        x['checks'][0]['revision']='fictional-old'
        self.assertIn('stale guardian evidence: security-credentials',
                      guardian_blockers(x,'education',False,'fictional-1'))

    def test_synthetic_cannot_clear_real_review(self):
        x=record(); x['synthetic']=True
        self.assertIn('synthetic records cannot clear release',
                      guardian_blockers(x,'education',False,'fictional-1'))

    def test_general_profile_cannot_bypass_student_or_family_checks(self):
        for audience in ('student', 'family'):
            with self.subTest(audience=audience):
                x=record('general',False)
                x['scope']['audience']=audience
                self.assertIn('education profile required for student or family audience',
                              guardian_blockers(x,'general',False,'fictional-1'))

    def test_general_profile_does_not_assert_school_law(self):
        codes = {code for code, _, _ in required_checks('general', False)}
        self.assertNotIn('education-ferpa',codes)
        self.assertIn('legal-policy-accuracy',codes)


if __name__ == '__main__':
    unittest.main()
