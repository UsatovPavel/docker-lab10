import importlib.util
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ApplicationRequestsTest(unittest.TestCase):
    def test_homepage_renders_each_application_identity(self):
        for name in ("app1", "app2"):
            with self.subTest(application=name):
                spec = importlib.util.spec_from_file_location(
                    f"lab10_{name}", ROOT / name / f"{name}.py"
                )
                module = importlib.util.module_from_spec(spec)
                sys.modules[spec.name] = module
                spec.loader.exec_module(module)
                module.app.testing = True
                response = module.app.test_client().get("/")
                self.assertEqual(response.status_code, 200)
                self.assertIn(
                    f"<h1>Hello World from {name}!</h1>",
                    response.get_data(as_text=True),
                )


if __name__ == "__main__":
    unittest.main()
