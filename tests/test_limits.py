import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from synthvoice import clean, plan, preview

class LimitsTest(unittest.TestCase):
    def test_long_phrase_rejected(self):
        with self.assertRaises(ValueError): plan("x" * 161)
    def test_non_printable_rejected(self):
        with self.assertRaises(ValueError): plan("status\x00git")
    def test_unknown_intent_rejected(self):
        with self.assertRaises(ValueError): plan("apague tudo agora")
    def test_ambiguous_git_asks_for_choice(self):
        with self.assertRaises(ValueError): plan("git")
    def test_status_plan_is_fixed_template(self):
        title, stages = plan("status do git")
        self.assertEqual(stages[0][0], "git"); self.assertIn("status", stages[0])
    def test_commits_count_bounds(self):
        _, stages = plan("últimos 99 commits")
        self.assertIn("99", stages[0])
        with self.assertRaises(ValueError): plan("últimos 100 commits")
    def test_clean_replaces_control_chars(self):
        self.assertEqual(clean("a\x00b"), "a b")
    def test_preview_joins_stages(self):
        self.assertIn("|", preview([["git", "log"], ["head"]]))

if __name__ == "__main__": unittest.main()
