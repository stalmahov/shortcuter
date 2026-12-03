import importlib.util
import pathlib
import unittest

spec = importlib.util.spec_from_file_location('sql_baseline', pathlib.Path(__file__).parents[2] / 'ci' / 'sql-baseline.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class BaselineTests(unittest.TestCase):
    def test_existing_diagnostics_are_visible_and_accepted(self):
        report = 'old.sql:2:1: warning: rule existing finding\n'
        self.assertEqual(mod.evaluate(report, 1, report)[0], 0)

    def test_relative_paths_from_teamcity_match_baseline(self):
        old = 'old.sql:2:1: warning: rule existing finding\n'
        self.assertEqual(mod.evaluate('./' + old, 1, old)[0], 0)

    def test_new_warning_fails(self):
        old = 'old.sql:2:1: warning: rule existing finding\n'
        new = old + 'new.sql:1:1: warning: another-rule new finding\n'
        self.assertEqual(mod.evaluate(new, 1, old)[0], 1)

    def test_same_warning_twice_is_new(self):
        old = 'old.sql:2:1: warning: rule existing finding\n'
        self.assertEqual(mod.evaluate(old + old, 1, old)[0], 1)

    def test_tool_error_cannot_pass_as_known_warning(self):
        old = 'old.sql:2:1: warning: rule existing finding\n'
        self.assertEqual(mod.evaluate(old + 'unexpected tool failure\n', 1, old)[0], 2)
        self.assertEqual(mod.evaluate('', 2, old)[0], 2)

    def test_clean_report_is_accepted(self):
        self.assertEqual(mod.evaluate('', 0, '')[0], 0)

if __name__ == '__main__':
    unittest.main()
