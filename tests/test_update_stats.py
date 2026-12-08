"""Pruebas unitarias para verificar detección real de tecnologías y cero fuga de nombres privados."""
import datetime as dt
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import update_stats


class UpdateStatsTests(unittest.TestCase):
    def test_classify_path_covers_devops_and_ignores_generated(self):
        self.assertEqual(update_stats.classify_path("infra/apps/argocd.yaml"), "Kubernetes / GitOps (YAML)")
        self.assertEqual(update_stats.classify_path("backend/Dockerfile"), "Docker")
        self.assertEqual(update_stats.classify_path("docker-compose.yml"), "Docker")
        self.assertEqual(update_stats.classify_path("ci/Jenkinsfile"), "Jenkins / CI")
        self.assertEqual(update_stats.classify_path("terraform/main.tf"), "Terraform (HCL)")
        self.assertEqual(update_stats.classify_path("models/gold.sql"), "SQL / dbt")
        self.assertEqual(update_stats.classify_path("scripts/deploy.sh"), "Bash / Shell")
        self.assertEqual(update_stats.classify_path("src/app.tsx"), "TypeScript / Next.js")
        self.assertEqual(update_stats.classify_path("etl/job.py"), "Python")
        self.assertIsNone(update_stats.classify_path("diagram.html"))
        self.assertIsNone(update_stats.classify_path("web/node_modules/pkg/index.ts"))
        self.assertIsNone(update_stats.classify_path("web/package-lock.json"))

    def test_tree_stats_idempotent_replace_and_no_repo_leak(self):
        ref_now = dt.datetime(2026, 12, 8, 22, 0, 0, tzinfo=dt.UTC)
        private_names = ["secret-k8s-infra", "secret-data-lakehouse"]

        def fake_get(path: str, _token: str):
            if path.startswith("/user/repos"):
                return [
                    {"name": "CrissCraxz", "full_name": "CrissCraxz/CrissCraxz", "default_branch": "main", "pushed_at": "2026-12-08T10:00:00Z", "archived": False, "fork": False},
                    {"name": "secret-k8s-infra", "full_name": "CrissCraxz/secret-k8s-infra", "default_branch": "main", "pushed_at": "2026-12-07T10:00:00Z", "archived": False, "fork": False},
                    {"name": "secret-data-lakehouse", "full_name": "CrissCraxz/secret-data-lakehouse", "default_branch": "main", "pushed_at": "2026-12-08T10:00:00Z", "archived": False, "fork": False},
                ]
            if "/commits?" in path:
                if "secret-k8s-infra" in path:
                    return [{}, {}, {}]
                if "secret-data-lakehouse" in path:
                    return [{}, {}, {}, {}, {}]
                return []
            if "/git/trees/" in path:
                if "secret-k8s-infra" in path:
                    return {"tree": [
                        {"type": "blob", "path": "infra/nessie.yaml"},
                        {"type": "blob", "path": "infra/rbac.yaml"},
                        {"type": "blob", "path": "terraform/main.tf"},
                        {"type": "blob", "path": "scripts/sync.sh"},
                        {"type": "blob", "path": "ci/Jenkinsfile"},
                        {"type": "blob", "path": "diagrams/arch.html"},
                    ]}
                if "secret-data-lakehouse" in path:
                    return {"tree": [
                        {"type": "blob", "path": "src/pipeline.py"},
                        {"type": "blob", "path": "Dockerfile"},
                        {"type": "blob", "path": "docker-compose.yml"},
                        {"type": "blob", "path": "dbt/model.sql"},
                        {"type": "blob", "path": "web/page.tsx"},
                        {"type": "blob", "path": "web/node_modules/a.ts"},
                    ]}
            return {}

        with tempfile.TemporaryDirectory() as tmpdir:
            readme = pathlib.Path(tmpdir) / "README.md"
            readme.write_text("# Perfil\n\n<!-- STATS:START -->\nviejo\n<!-- STATS:END -->\n", encoding="utf-8")
            tot_c, tot_f, active = update_stats.update_readme_content(readme, "tok", owner="CrissCraxz", getter=fake_get, now=ref_now)
            first = readme.read_text(encoding="utf-8")
            tot_c2, tot_f2, active2 = update_stats.update_readme_content(readme, "tok", owner="CrissCraxz", getter=fake_get, now=ref_now)
            second = readme.read_text(encoding="utf-8")

        self.assertEqual((tot_c, tot_f, active), (8, 10, 2))
        self.assertEqual((tot_c2, tot_f2, active2), (8, 10, 2))
        self.assertEqual(first, second)
        self.assertIn("8 commits en repos activos", first)
        self.assertIn("10 archivos fuente", first)
        self.assertIn("Kubernetes / GitOps (YAML)", first)
        self.assertIn("Docker", first)
        self.assertIn("Terraform (HCL)", first)
        self.assertIn("SQL / dbt", first)
        self.assertIn("Jenkins / CI", first)
        self.assertIn("Python", first)
        self.assertNotIn("HTML", first)
        for hidden in private_names:
            self.assertNotIn(hidden, first)


if __name__ == "__main__":
    unittest.main()
