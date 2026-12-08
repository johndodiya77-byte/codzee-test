import unittest

from src import tasks


class TaskTests(unittest.TestCase):
    def setUp(self):
        tasks.clear_tasks()

    def test_add_and_list(self):
        task = tasks.add_task("Read the review")
        self.assertEqual(task["title"], "Read the review")
        self.assertEqual(len(tasks.list_tasks()), 1)

    def test_complete_existing_task(self):
        task = tasks.add_task("Check findings")
        self.assertTrue(tasks.complete_task(task["id"]))
        self.assertTrue(tasks.list_tasks()[0]["done"])

    def test_unknown_task_returns_false(self):
        self.assertFalse(tasks.complete_task(999))


if __name__ == "__main__":
    unittest.main()
