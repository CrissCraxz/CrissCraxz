"""Unit tests for deployed services mapping, technical areas, technologies, and privacy."""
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
        self.assertEqual(update_stats.classify_path("grafana/dashboards/k3s.json"), "Observability (Grafana/Prom)")
        self.assertEqual(update_stats.classify_path("prometheus/rules/alerts.yaml"), "Observability (Grafana/Prom)")
        self.assertEqual(update_stats.classify_path("models/gold.sql"), "SQL / dbt")
        self.assertEqual(update_stats.classify_path("scripts/deploy.sh"), "Bash / Shell")
        self.assertEqual(update_stats.classify_path("src/app.tsx"), "TypeScript / Next.js")
        self.assertEqual(update_stats.classify_path("etl/job.py"), "Python (Spark / Django / Ops)")
        self.assertIsNone(update_stats.classify_path("diagram.html"))
        self.assertIsNone(update_stats.classify_path("web/node_modules/pkg/index.ts"))
        self.assertIsNone(update_stats.classify_path("web/package-lock.json"))

    def test_deployed_services_and_metrics_render_in_english_with_zero_leaks(self):
        ref_now = dt.datetime(2026, 12, 8, 22, 0, 0, tzinfo=dt.UTC)
        private_names = ["secret-k8s-infra", "secret-data-lakehouse", "secret-docs-site"]

        def fake_get(path: str, _token: str):
            if path.startswith("/user/repos"):
                return [
                    {"name": "CrissCraxz", "full_name": "CrissCraxz/CrissCraxz", "default_branch": "main", "pushed_at": "2026-12-08T10:00:00Z", "archived": False, "fork": False, "topics": []},
                    {"name": "secret-k8s-infra", "full_name": "CrissCraxz/secret-k8s-infra", "default_branch": "main", "pushed_at": "2026-12-07T10:00:00Z", "archived": False, "fork": False, "topics": []},
                    {"name": "secret-data-lakehouse", "full_name": "CrissCraxz/secret-data-lakehouse", "default_branch": "main", "pushed_at": "2026-12-08T10:00:00Z", "archived": False, "fork": False, "topics": ["area-data"]},
                    {"name": "secret-docs-site", "full_name": "CrissCraxz/secret-docs-site", "default_branch": "main", "pushed_at": "2026-12-08T10:00:00Z", "archived": False, "fork": False, "topics": ["area-docs"]},
                ]
            if "/commits?" in path:
                if "secret-k8s-infra" in path:
                    return [{}, {}, {}]
                if "secret-data-lakehouse" in path:
                    return [{}, {}, {}, {}, {}]
                if "secret-docs-site" in path:
                    return [{}, {}]
                return []
            if "/git/trees/" in path:
                if "secret-k8s-infra" in path:
                    return {"tree": [
                        {"type": "blob", "path": "infrastructure/apps/argocd-app.yaml"},
                        {"type": "blob", "path": "infrastructure/apps/rook-ceph-cluster-app.yaml"},
                        {"type": "blob", "path": "infrastructure/apps/vault-app.yaml"},
                        {"type": "blob", "path": "infrastructure/apps/authentik-app.yaml"},
                        {"type": "blob", "path": "infrastructure/apps/nessie-app.yaml"},
                        {"type": "blob", "path": "infrastructure/apps/trino-app.yaml"},
                        {"type": "blob", "path": "infrastructure/apps/openmetadata-app.yaml"},
                        {"type": "blob", "path": "infrastructure/apps/prometheus-app.yaml"},
                        {"type": "blob", "path": "infrastructure/apps/jenkins-app.yaml"},
                        {"type": "blob", "path": "infrastructure/mklrnng/admission.yaml"},
                        {"type": "blob", "path": "infrastructure/cloudflare/tunnel.yaml"},
                        {"type": "blob", "path": "grafana/dashboards/k3s.json"},
                    ]}
                if "secret-data-lakehouse" in path:
                    return {"tree": [
                        {"type": "blob", "path": "backend/spark_runner.py"},
                        {"type": "blob", "path": "backend/gx/plata.py"},
                        {"type": "blob", "path": "dbt/models/oro.sql"},
                        {"type": "blob", "path": "streaming/redpanda.py"},
                        {"type": "blob", "path": "dags/airflow_pipeline.py"},
                        {"type": "blob", "path": "ml/mlflow_train.py"},
                        {"type": "blob", "path": "bi/superset_sync.py"},
                    ]}
                if "secret-docs-site" in path:
                    return {"tree": [
                        {"type": "blob", "path": "web/src/data/services.ts"},
                        {"type": "blob", "path": "web/public/img/spark.png"},
                    ]}
            return {}

        with tempfile.TemporaryDirectory() as tmpdir:
            readme = pathlib.Path(tmpdir) / "README.md"
            readme.write_text("# Profile\n\n<!-- STATS:START -->\nold\n<!-- STATS:END -->\n", encoding="utf-8")
            c1, f1, s1, r1 = update_stats.update_readme_content(readme, "tok", owner="CrissCraxz", getter=fake_get, now=ref_now)
            first = readme.read_text(encoding="utf-8")
            c2, f2, s2, r2 = update_stats.update_readme_content(readme, "tok", owner="CrissCraxz", getter=fake_get, now=ref_now)
            second = readme.read_text(encoding="utf-8")

        self.assertEqual((c1, f1, s1, r1), (10, 20, 17, 3))
        self.assertEqual((c2, f2, s2, r2), (10, 20, 17, 3))
        self.assertEqual(first, second)
        self.assertIn("9 ArgoCD apps", first)
        self.assertIn("17 deployed services detected", first)
        self.assertIn("https://blog.tatocraxz.com/services/kubernetes-k3s/", first)
        self.assertIn("https://blog.tatocraxz.com/services/ceph-rook/", first)
        self.assertIn("By technical area (10 commits)", first)
        self.assertIn("Data Platforms, Lakehouse & APIs", first)
        self.assertIn("Kubernetes, GitOps & Observability", first)
        self.assertIn("By real technology (20 source files across active repos)", first)
        self.assertIn("Observability (Grafana/Prom)", first)
        self.assertNotIn("HTML", first)
        for hidden in private_names:
            self.assertNotIn(hidden, first)


if __name__ == "__main__":
    unittest.main()
