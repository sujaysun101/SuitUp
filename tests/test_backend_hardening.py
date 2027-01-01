import ast
import sys
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
MAIN_PY = BACKEND_DIR / "main.py"
CLERK_PY = BACKEND_DIR / "clerk.py"


class TestSuitUpBackendHardening(unittest.TestCase):
    def test_tailor_resume_uses_resume_file_not_undefined_file(self):
        source = MAIN_PY.read_text(encoding="utf-8")
        self.assertNotIn("await file.read()", source)
        self.assertIn("await resume_file.read(MAX_RESUME_BYTES + 1)", source)

    def test_upload_cap_and_error_handling_hardened(self):
        source = MAIN_PY.read_text(encoding="utf-8")
        self.assertIn("MAX_RESUME_BYTES = 10 * 1024 * 1024", source)
        self.assertIn("except HTTPException:\n        raise", source)
        self.assertNotIn('f"Resume parsing failed: {str(e)}"', source)
        self.assertNotIn('f"Resume tailoring failed: {str(e)}"', source)
        self.assertNotIn('"chrome-extension://*"', source)
        self.assertIn("allow_origin_regex=", source)

    def test_clerk_client_validates_key_and_sets_timeout(self):
        source = CLERK_PY.read_text(encoding="utf-8")
        tree = ast.parse(source)
        # Ensure every requests.get / requests.patch call passes timeout=...
        calls = [
            n for n in ast.walk(tree)
            if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and isinstance(n.func.value, ast.Name)
            and n.func.value.id == "requests"
            and n.func.attr in ("get", "patch")
        ]
        self.assertEqual(len(calls), 2)
        for call in calls:
            self.assertTrue(any(kw.arg == "timeout" for kw in call.keywords), "Missing timeout kwarg on requests call")
        if str(BACKEND_DIR) not in sys.path:
            sys.path.insert(0, str(BACKEND_DIR))
        import clerk
        with self.assertRaises(ValueError):
            clerk.ClerkClient("")


if __name__ == "__main__":
    unittest.main()
