import unittest

from tests.support import DEFAULT_CASES, TempLab


class TestableEntryPointTests(unittest.TestCase):
    def setUp(self):
        self.lab = TempLab()
        self.addCleanup(self.lab.cleanup)

    def test_app_uses_synthetic_answer_key_and_temp_database(self):
        module = self.lab.load_app()
        self.assertEqual(module.GROUND_TRUTH_PATH, self.lab.ground_truth)
        self.assertEqual([case["key"] for case in module.CASES], [case["key"] for case in DEFAULT_CASES])
        self.assertEqual(module.app.config["SQLALCHEMY_DATABASE_URI"], self.lab.database_url)

    def test_initialize_seeds_temp_database(self):
        module = self.lab.load_app()
        module.initialize()
        with module.app.app_context():
            self.assertEqual(module.BenchmarkCase.query.count(), len(DEFAULT_CASES))
            self.assertEqual(module.ReviewTool.query.count(), len(module.TOOLS))


if __name__ == "__main__":
    unittest.main()
