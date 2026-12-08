"""Pruebas unitarias para verificar clasificación, reemplazo idempotente y cero fuga de nombres privados."""
import datetime as dt
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import update_stats


class UpdateStatsTests(unittest.TestCase):
    def test_topic_classification_idempotent_replace_and_no_repo_leak(self):
        ref_now = dt.datetime(2026, 12, 8, 22, 0, 0, tzinfo=dt.UTC)
        private_names = [
            "CrissCraxz",
            "secret-k8s-infra",
            "secret-data-lakehouse",
            "secret-ci-pipelines",
        ]

        def fake_get(path: str, _token: str):
            if path.startswith("/user/repos"):
                return [
                    {"name": "CrissCraxz", "full_name": "CrissCraxz/CrissCraxz", "pushed_at": "2026-12-08T10:00:00Z", "archived": False, "fork": False, "topics": []},
                    {"name": "secret-k8s-infra", "full_name": "CrissCraxz/secret-k8s-infra", "pushed_at": "2026-12-07T10:00:00Z", "archived": False, "fork": False, "topics": ["area-k8s"]},
                    {"name": "secret-data-lakehouse", "full_name": "CrissCraxz/secret-data-lakehouse", "pushed_at": "2026-12-08T10:00:00Z", "archived": False, "fork": False, "topics": []},
                    {"name": "secret-ci-pipelines", "full_name": "CrissCraxz/secret-ci-pipelines", "pushed_at": "2026-12-01T10:00:00Z", "archived": False, "fork": False, "topics": ["area-ci"]},
                    {"name": "old-archived", "full_name": "CrissCraxz/old-archived", "pushed_at": "2026-12-01T10:00:00Z", "archived": True, "fork": False, "topics": []},
                ]
            if "/commits?" in path:
                if "secret-k8s-infra" in path:
                    return [{}, {}, {}]
                if "secret-data-lakehouse" in path:
                    return [{}, {}, {}, {}, {}, {}]
                if "secret-ci-pipelines" in path:
                    return [{}]
                return []
            if path.endswith("/languages"):
                if "secret-k8s-infra" in path:
                    return {"HCL": 4000, "Shell": 1000}
                if "secret-data-lakehouse" in path:
                    return {"Python": 12000, "SQL": 3000}
                if "secret-ci-pipelines" in path:
                    return {"Groovy": 2000}
            return {}

        with tempfile.TemporaryDirectory() as tmpdir:
            readme = pathlib.Path(tmpdir) / "README.md"
            readme.write_text(
                "# Perfil\n\n<!-- STATS:START -->\nviejo\n<!-- STATS:END -->\n\nPie.\n",
                encoding="utf-8",
            )
            tot, active = update_stats.update_readme_content(readme, "tok", owner="CrissCraxz", getter=fake_get, now=ref_now)
            first = readme.read_text(encoding="utf-8")
            tot2, active2 = update_stats.update_readme_content(readme, "tok", owner="CrissCraxz", getter=fake_get, now=ref_now)
            second = readme.read_text(encoding="utf-8")

        self.assertEqual((tot, active), (10, 3))
        self.assertEqual((tot2, active2), (10, 3))
        self.assertEqual(first, second)
        self.assertIn("Por área técnica (10 commits)", first)
        self.assertIn("Plataformas de Datos, Lakehouse & APIs", first)
        self.assertIn("Kubernetes, GitOps & Observabilidad", first)
        self.assertIn("CI/CD & Pruebas E2E", first)
        for hidden in private_names[1:]:
            self.assertNotIn(hidden, first)


if __name__ == "__main__":
    unittest.main()
