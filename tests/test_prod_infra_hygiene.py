import pathlib
import unittest


class TestSuitUpProdInfraHygiene(unittest.TestCase):
    def setUp(self) -> None:
        self.root = pathlib.Path(__file__).resolve().parent.parent

    def test_env_example_no_dummy_secrets_or_wildcard_cors(self) -> None:
        text = (self.root / "backend" / ".env.example").read_text(encoding="utf-8")
        self.assertNotIn("your_openai_api_key_here", text)
        self.assertNotIn("your_secret_key_here", text)
        self.assertNotIn('chrome-extension://*', text)
        for key in ("ADMIN_EMAIL=", "ADMIN_PASSWORD=", "ADMIN_NAME=", "CORS_ORIGINS="):
            self.assertIn(key, text)

    def test_migration_and_dockerfile_hardened(self) -> None:
        sql = (self.root / "backend" / "migrations" / "001_users_jobs_resumes.sql").read_text(encoding="utf-8")
        self.assertIn("verified_no_invented_metrics", sql)
        self.assertIn("role IN ('viewer', 'member', 'admin')", sql)
        dockerfile = (self.root / "backend" / "Dockerfile").read_text(encoding="utf-8")
        self.assertIn("USER appuser", dockerfile)
        self.assertIn("HEALTHCHECK", dockerfile)
        self.assertTrue((self.root / "loadtest" / "k6_smoke.js").exists())


if __name__ == "__main__":
    unittest.main()
