import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import database


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.sqlite3"
        self.path_patcher = patch.object(database, "DB_PATH", self.db_path)
        self.path_patcher.start()
        database.init_db()

    def tearDown(self):
        self.path_patcher.stop()
        self.temp_dir.cleanup()

    def test_duplicate_urls_are_ignored_and_non_naukri_urls_rejected(self):
        job = ("Developer", "Example Co", "https://www.naukri.com/job-listing-1")
        self.assertTrue(database.add_job(*job))
        self.assertFalse(database.add_job("Different title", "Other Co", job[2]))
        with self.assertRaises(ValueError):
            database.add_job("Developer", "Example Co", "https://example.com/job")
        self.assertEqual(len(database.get_jobs()), 1)

    def test_successful_applications_are_limited_and_locked(self):
        for index in range(database.DAILY_APPLICATION_LIMIT + 1):
            database.add_job(
                f"Developer {index}",
                "Example Co",
                f"https://www.naukri.com/job-listing-{index}",
            )

        jobs = database.get_jobs()
        for job in jobs[: database.DAILY_APPLICATION_LIMIT]:
            database.update_status(job["id"], "applied")

        with self.assertRaises(database.DailyLimitReached):
            database.update_status(jobs[-1]["id"], "applied")
        with self.assertRaises(ValueError):
            database.update_status(jobs[0]["id"], "skipped")
        self.assertEqual(database.get_counts()["applied_today"], database.DAILY_APPLICATION_LIMIT)

    def test_application_status_can_be_saved_with_job_and_is_limited(self):
        self.assertTrue(
            database.add_job(
                "Developer",
                "Example Co",
                "https://www.naukri.com/job-listing-applied",
                status="applied",
            )
        )
        self.assertEqual(database.get_counts()["applied_today"], 1)


if __name__ == "__main__":
    unittest.main()
