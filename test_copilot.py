import unittest

from copilot import build_report, classify_pr


class ClassifyPRTests(unittest.TestCase):
    def test_draft_pr_is_needs_work_and_blocks_report(self):
        pr = {"number": 1, "is_draft": True}
        status, reasons = classify_pr(pr, stale_days=7, strict=False)
        report, blocked = build_report([pr], stale_days=7, strict=False)
        self.assertEqual(status, "Needs Work")
        self.assertIn("draft PR", reasons)
        self.assertTrue(blocked)
        self.assertIn("Needs Work", report)

    def test_stale_open_pr_is_stale(self):
        pr = {"number": 2, "days_waiting": 7}
        status, reasons = classify_pr(pr, stale_days=7, strict=False)
        self.assertEqual(status, "Stale")
        self.assertTrue(any("stale" in reason for reason in reasons))

    def test_docs_only_pr_does_not_fail_for_missing_tests(self):
        pr = {"number": 3, "changed_files": 5, "has_docs": True, "has_tests": False}
        status, reasons = classify_pr(pr, stale_days=7, strict=False)
        self.assertEqual(status, "Ready")
        self.assertEqual(reasons, [])

    def test_merged_pr_is_in_changelog_and_never_stale(self):
        pr = {
            "number": 4,
            "title": "Merged change",
            "author": "dev",
            "merged": True,
            "days_waiting": 30,
        }
        status, reasons = classify_pr(pr, stale_days=7, strict=False)
        report, blocked = build_report([pr], stale_days=7, strict=False)
        self.assertEqual(status, "Merged")
        self.assertEqual(reasons, [])
        self.assertIn("- #4 Merged change (@dev)", report)
        self.assertNotIn("| #4 |", report)
        self.assertNotIn("Stale", report)
        self.assertFalse(blocked)

    def test_strict_mode_blocks_diff_over_15_files(self):
        pr = {"number": 5, "changed_files": 16, "has_tests": True}
        status, reasons = classify_pr(pr, stale_days=7, strict=True)
        _, blocked = build_report([pr], stale_days=7, strict=True)
        self.assertEqual(status, "Needs Work")
        self.assertTrue(any("large diff" in reason for reason in reasons))
        self.assertTrue(blocked)


if __name__ == "__main__":
    unittest.main()
