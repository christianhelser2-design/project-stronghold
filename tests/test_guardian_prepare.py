import unittest
from scripts.guardian_gate import guardian_blockers, required_checks
from scripts.guardian_prepare import prepare_record

class PrepareTests(unittest.TestCase):
    def test_default_includes_education_and_ai(self):
        r = prepare_record('Fictional card', 'v1', 'teacher', 'drafter', '2026-12-09')
        self.assertEqual({c['id'] for c in r['checks']}, {c[0] for c in required_checks('education', True)})
        self.assertTrue(all(c['status'] == 'unverified' and not c['evidence'] for c in r['checks']))
    def test_template_never_clears_release(self):
        r = prepare_record('Fictional card', 'v1', 'student', 'drafter', '2026-12-09')
        self.assertTrue(r['synthetic'])
        self.assertFalse(r['review']['independent'])
        self.assertTrue(guardian_blockers(r, 'education', True, 'v1'))
    def test_student_and_family_cannot_choose_general(self):
        for audience in ('student', 'family'):
            with self.assertRaises(ValueError):
                prepare_record('Fictional card', 'v1', audience, 'drafter', '2026-12-09', profile='general')
    def test_dates_and_empty_values_rejected(self):
        for artifact, day in (('', '2026-12-09'), ('card', 'bad')):
            with self.assertRaises(ValueError):
                prepare_record(artifact, 'v1', 'teacher', 'drafter', day)
