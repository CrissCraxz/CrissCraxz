"""Pruebas unitarias para áreas técnicas (commits), tecnologías reales (árbol git) y privacidad."""
import datetime as dt
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import update_stats


class UpdateStatsTests(unittest.TestCase):
    def test_classify_path_covers_all_9_buckets_and_ignores_generated(self):
        self.assertEqual(update_stats.classify_path("infra/apps/argocd.yaml"), "Kubernetes / GitOps (YAML)")
        self.assertEqual(update_stats.classify_path("backend/Dockerfile"), "Docker")
        self.assertEqual(update_stats.classify_path("docker-compose.yml"), "Docker")
        self.assertEqual(update_stats.classify_path("ci/Jenkinsfile"), "CI/CD (Jenkins / Actions)")
        self.assertEqual(update_stats.classify_path("jobs/deploy/job.yaml"), "CI/CD (Jenkins / Actions)")
        self.assertEqual(update_stats.classify_path(".github/workflows/ci.yml"), "CI/CD (Jenkins / Actions)")
        self.assertEqual(update_stats.classify_path("terraform/main.tf"), "Terraform (HCL)")
        self.assertEqual(update_stats.classify_path("grafana/dashboards/k3s.json"), "Observabilidad (Grafana/Prom)")
        self.assertEqual(update_stats.classify_path("prometheus/rules/alerts.yaml"), "Observabilidad (Grafana/Prom)")
        self.assertEqual(update_stats.classify_path("models/gold.sql"), "SQL / dbt")
        self.assertEqual(update_stats.classify_path("scripts/deploy.sh"), "Bash / Shell")
        self.assertEqual(update_stats.classify_path("src/app.tsx"), "TypeScript / Next.js")
        self.assertEqual(update_stats.classify_path("etl/job.py"), "Python (Spark / Django / Ops)")
        self.assertIsNone(update_stats.classify_path("diagram.html"))
        self.assertIsNone(update_stats.classify_path("web/node_modules/pkg/index.ts"))
        self.assertIsNone(update_stats.classify_path("web/package-lock.json"))

    def test_both_sections_render_idempotently_with_zero_repo_leak(self):
        ref_now = dt.datetime(2026, 12, 8, 22, 0, 0, tzinfo=dt.UTC)
        private_names = ["secret-k8s-infra", "secret-data-lakehouse", "secret-ci-runner"]

        def fake_get(path: str, _token: str):
            if path.startswith("/user/repos"):
                return [
                    {"name": "CrissCraxz", "full_name": "CrissCraxz/CrissCraxz", "default_branch": "main", "pushed_at": "2026-12-08T10:00:00Z", "archived": False, "fork": False, "topics": []},
                    {"name": "secret-k8s-infra", "full_name": "CrissCraxz/secret-k8s-infra", "default_branch": "main", "pushed_at": "2026-12-07T10:00:00Z", "archived": False, "fork": False, "topics": []},
                    {"name": "secret-data-lakehouse", "full_name": "CrissCraxz/secret-data-lakehouse", "default_branch": "main", "pushed_at": "2026-12-08T10:00:00Z", "archived": False, "fork": False, "topics": ["area-data"]},
                    {"name": "secret-ci-runner", "full_name": "CrissCraxz/secret-ci-runner", "default_branch": "main", "pushed_at": "2026-12-05T10:00:00Z", "archived": False, "fork": False, "topics": ["area-ci"]},
                ]
            if "/commits?" in path:
                if "secret-k8s-infra" in path:
                    return [{}, {}, {}]
                if "secret-data-lakehouse" in path:
                    return [{}, {}, {}, {}, {}]
                if "secret-ci-runner" in path:
                    return [{}, {}]
                return []
            if "/git/trees/" in path:
                if "secret-k8s-infra" in path:
                    return {"tree": [
                        {"type": "blob", "path": "infra/nessie.yaml"},
                        {"type": "blob", "path": "infra/rbac.yaml"},
                        {"type": "blob", "path": "terraform/main.tf"},
                        {"type": "blob", "path": "grafana/dashboards/k3s.json"},
                        {"type": "blob", "path": "scripts/sync.sh"},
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
                if "secret-ci-runner" in path:
                    return {"tree": [
                        {"type": "blob", "path": "ci/Jenkinsfile"},
                        {"type": "blob", "path": "jobs/deploy/job.yaml"},
                        {"type": "blob", "path": ".github/workflows/ci.yml"},
                    ]}
            return {}

        with tempfile.TemporaryDirectory() as tmpdir:
            readme = pathlib.Path(tmpdir) / "README.md"
            readme.write_text("# Perfil\n\n<!-- STATS:START -->\nviejo\n<!-- STATS:END -->\n", encoding="utf-8")
            tot_c, tot_f, active = update_stats.update_readme_content(readme, "tok", owner="CrissCraxz", getter=fake_get, now=ref_now)
            first = readme.read_text(encoding="utf-8")
            tot_c2, tot_f2, active2 = update_stats.update_readme_content(readme, "tok", owner="CrissCraxz", getter=fake_get, now=ref_now)
            second = readme.read_text(encoding="utf-8")

        self.assertEqual((tot_c, tot_f, active), (10, 13, 3))
        self.assertEqual((tot_c2, tot_f2, active2), (10, 13, 3))
        self.assertEqual(first, second)
        self.assertIn("Por área técnica (10 commits)", first)
        self.assertIn("Plataformas de Datos, Lakehouse & APIs", first)
        self.assertIn("Kubernetes, GitOps & Observabilidad", first)
        self.assertIn("CI/CD & Pruebas E2E", first)
        self.assertIn("Por tecnología real (13 archivos fuente en repos activos)", first)
        self.assertIn("Observabilidad (Grafana/Prom)", first)
        self.assertIn("CI/CD (Jenkins / Actions)", first)
        self.assertIn("Docker", first)
        self.assertIn("Terraform (HCL)", first)
        self.assertIn("SQL / dbt", first)
        self.assertNotIn("HTML", first)
        for hidden in private_names:
            self.assertNotIn(hidden, first)


if __name__ == "__main__":
    unittest.main()
