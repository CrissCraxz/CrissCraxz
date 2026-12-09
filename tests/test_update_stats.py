"""Unit tests for deployed services mapping and privacy."""
import datetime as dt
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import update_stats


class UpdateStatsTests(unittest.TestCase):
    def test_is_ops_or_code_path_filters_generated_and_static_assets(self):
        for valid in (
            "infra/apps/argocd.yaml",
            "backend/Dockerfile",
            "docker-compose.yml",
            "ci/Jenkinsfile",
            "jobs/deploy/job.yaml",
            "terraform/main.tf",
            "models/gold.sql",
            "etl/job.py",
            "scripts/deploy.sh",
            "grafana/dashboards/k3s.json",
        ):
            self.assertTrue(update_stats.is_ops_or_code_path(valid), valid)

        for ignored in (
            "diagram.html",
            "web/public/img/spark.png",
            "web/node_modules/pkg/index.py",
            "web/package-lock.json",
            "web/static/app.min.js",
        ):
            self.assertFalse(update_stats.is_ops_or_code_path(ignored), ignored)

    def test_deployed_services_render_in_english_with_zero_leaks(self):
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
            a1, s1, r1 = update_stats.update_readme_content(readme, "tok", owner="CrissCraxz", getter=fake_get, now=ref_now)
            first = readme.read_text(encoding="utf-8")
            a2, s2, r2 = update_stats.update_readme_content(readme, "tok", owner="CrissCraxz", getter=fake_get, now=ref_now)
            second = readme.read_text(encoding="utf-8")

        self.assertEqual((a1, s1, r1), (9, 17, 3))
        self.assertEqual((a2, s2, r2), (9, 17, 3))
        self.assertEqual(first, second)
        self.assertIn("9 ArgoCD Application manifests", first)
        self.assertIn("17 platform services mapped", first)
        self.assertIn("| Layer | Service (technical write-up) | Operational role |", first)
        self.assertNotIn("| Artifacts |", first)
        self.assertIn("https://blog.tatocraxz.com/services/kubernetes-k3s/", first)
        self.assertIn("https://blog.tatocraxz.com/services/ceph-rook/", first)
        self.assertNotIn("commits", first)
        self.assertNotIn("By technical area", first)
        self.assertNotIn("By real technology", first)
        self.assertNotIn("HTML", first)
        for hidden in private_names:
            self.assertNotIn(hidden, first)


if __name__ == "__main__":
    unittest.main()
