"""Updates the README STATS block with the deployed services inventory from active repos."""
from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from typing import Any

API = "https://api.github.com"
START_MARK = "<!-- STATS:START -->"
END_MARK = "<!-- STATS:END -->"
WINDOW_DAYS = 90
SERVICE_BASE_URL = "https://blog.tatocraxz.com/services"

SKIP_DIRS = frozenset({
    "node_modules",
    ".next",
    "out",
    ".git",
    "__pycache__",
    ".venv",
    "venv",
    "dist",
    "build",
    "graphify-out",
    "resultados",
    "anteriores",
})

INFRA_FILE_EXTS = (".yaml", ".yml", ".py", ".tf", ".tfvars", ".sh", ".sql", ".sqlx", ".json")

DEPLOYED_SERVICES: tuple[tuple[str, str, str, str, tuple[str, ...]], ...] = (
    ("Kubernetes (k3s)", "kubernetes-k3s", "Infra & GitOps", "3-node cluster, ResourceQuotas, NetworkPolicies, and PodSecurity", ("k3s", "admission.yaml", "namespace.yaml", "rbac.yaml", "descheduler", "image-prepuller", "kustomization.yaml")),
    ("ArgoCD (GitOps)", "argocd-gitops", "Infra & GitOps", "Declarative app-of-apps deployment and self-healing sync", ("argocd", "-app.yaml", "root-app.yaml", "projects.yaml")),
    ("Rook-Ceph (S3)", "ceph-rook", "Storage", "Distributed S3 with IAM, STS, encryption, and Object Lock", ("rook-ceph", "ceph")),
    ("HashiCorp Vault", "vault", "Security", "Dynamic secrets and Ceph encryption (zero secrets in Git)", ("vault",)),
    ("Authentik (SSO/MFA)", "authentik-sso", "Security", "OIDC identity, MFA, and blueprints as code", ("authentik", "auth-blueprint")),
    ("Cloudflare Tunnel/Access", "cloudflare", "Security", "Zero open router ports, Access policies, and WAF", ("cloudflare", "tunnel")),
    ("Apache Spark / Connect", "apache-spark", "Lakehouse", "Distributed processing with ephemeral executors on k3s", ("spark",)),
    ("Apache Iceberg & Nessie", "project-nessie", "Lakehouse", "ACID tables and Git-like branching catalog with CEL rules", ("nessie", "iceberg")),
    ("Trino", "trino", "Lakehouse", "Federated SQL engine with query audit and column-level lineage", ("trino",)),
    ("Apache Superset", "superset", "BI & Analytics", "Gold-layer business dashboards over Trino + SSO", ("superset",)),
    ("Redpanda (Kafka)", "redpanda-streaming", "Streaming", "Kafka-compatible real-time event ingestion", ("redpanda", "stream-replay", "replay.py")),
    ("Apache Airflow", "apache-airflow", "Orchestration", "KubernetesExecutor DAGs with one isolated pod per task", ("airflow",)),
    ("dbt & Great Expectations", "dbt-gx", "Quality & SQL", "Versioned SQL transforms and automated data quality contracts", ("dbt", "great_expectations", "/gx/", "gx_", "gx.")),
    ("OpenMetadata", "openmetadata", "Governance", "Data catalog, PII tags, and automated column-level lineage", ("openmetadata", "omd")),
    ("MLflow & MLServer", "mlflow-mlserver", "MLOps", "Model registry on Ceph S3 and REST inference serving", ("mlflow", "mlserver", "nvidia")),
    ("Jenkins & CI/CD", "jenkins-cicd", "CI/CD", "Pipelines as code (lint, SAST, Trivy scans, and E2E suites)", ("jenkins", "jenkinsfile", "job.yaml", ".github/workflows")),
    ("Prometheus & Grafana", "prometheus-grafana", "Observability", "Cluster metrics, dashboards, and promtool-validated alerts", ("prometheus", "grafana", "dashboards", "alerts", "alerting")),
)


def gh_get(path: str, token: str) -> Any:
    req = urllib.request.Request(
        f"{API}{path}",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "profile-stats-updater",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def list_owner_repos(token: str, getter: Callable[[str, str], Any] = gh_get) -> list[dict[str, Any]]:
    repos: list[dict[str, Any]] = []
    for page in range(1, 11):
        batch = getter(f"/user/repos?affiliation=owner&per_page=100&page={page}", token)
        if not isinstance(batch, list) or not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
    return repos


def is_ignored_path(rel_path: str) -> bool:
    p = pathlib.PurePosixPath(rel_path)
    if any(part in SKIP_DIRS for part in p.parts):
        return True
    low = p.name.lower()
    return low == "package-lock.json" or low.endswith((".min.js", ".min.css"))


def is_ops_or_code_path(rel_path: str) -> bool:
    if is_ignored_path(rel_path):
        return False
    low = pathlib.PurePosixPath(rel_path).name.lower()
    if low.startswith(("dockerfile", "docker-compose", "jenkinsfile")) or low.endswith(".dockerfile"):
        return True
    return low.endswith(INFRA_FILE_EXTS)


def list_tree_paths(
    full_name: str,
    default_branch: str,
    token: str,
    getter: Callable[[str, str], Any] = gh_get,
) -> list[str]:
    branch = urllib.parse.quote(default_branch or "main", safe="")
    try:
        data = getter(f"/repos/{full_name}/git/trees/{branch}?recursive=1", token)
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 409):
            return []
        raise
    if not isinstance(data, dict):
        return []
    return [
        str(node["path"])
        for node in (data.get("tree") or [])
        if isinstance(node, dict) and node.get("type") == "blob" and node.get("path")
    ]


def detect_services(rel_path: str, service_counts: dict[str, int]) -> None:
    low = rel_path.lower()
    for name, _slug, _layer, _summary, tokens in DEPLOYED_SERVICES:
        if any(tok in low for tok in tokens):
            service_counts[name] = service_counts.get(name, 0) + 1


def build_block(
    service_counts: dict[str, int],
    argocd_apps: int,
    today: str,
) -> str:
    detected_rows = [svc for svc in DEPLOYED_SERVICES if service_counts.get(svc[0], 0) > 0]

    lines = [
        f"> Automatically updated by GitHub Actions ({today} UTC · {argocd_apps} ArgoCD apps · {len(detected_rows)} deployed services detected across active repositories, private included with no repo names exposed).",
        "",
        "### Deployed Services (detected from GitOps manifests & source trees)",
        "",
        "| Layer | Service (technical write-up) | Operational role | Artifacts |",
        "|---|---|---|---:|",
    ]
    for name, slug, layer, summary, _tokens in detected_rows:
        cnt = service_counts[name]
        lines.append(f"| {layer} | [{name}]({SERVICE_BASE_URL}/{slug}/) | {summary} | {cnt} |")

    return "\n".join(lines)


def update_readme_content(
    readme_path: pathlib.Path,
    token: str,
    owner: str = "",
    getter: Callable[[str, str], Any] = gh_get,
    now: dt.datetime | None = None,
) -> tuple[int, int, int]:
    """Computes deployed services from active repositories, updating STATS."""
    ref_now = now or dt.datetime.now(dt.UTC)
    since_iso = (ref_now - dt.timedelta(days=WINDOW_DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    owner_lower = owner.strip().lower()

    service_counts: dict[str, int] = {}
    argocd_apps = 0
    active_repos = 0

    for repo in list_owner_repos(token, getter=getter):
        if repo.get("archived") or repo.get("fork"):
            continue
        if owner_lower and str(repo.get("name", "")).lower() == owner_lower:
            continue
        pushed_at = str(repo.get("pushed_at") or "")
        if pushed_at and pushed_at < since_iso:
            continue

        active_repos += 1
        topics = [str(t) for t in (repo.get("topics") or [])]
        is_docs_repo = "area-docs" in {t.lower() for t in topics}
        if is_docs_repo:
            continue

        full_name = str(repo["full_name"])
        default_branch = str(repo.get("default_branch") or "main")
        for rel_path in list_tree_paths(full_name, default_branch, token, getter=getter):
            if is_ops_or_code_path(rel_path):
                low = rel_path.lower()
                if "apps/" in low and low.endswith("-app.yaml"):
                    argocd_apps += 1
                detect_services(rel_path, service_counts)

    detected_services = sum(1 for s in DEPLOYED_SERVICES if service_counts.get(s[0], 0) > 0)
    block = build_block(service_counts, argocd_apps, ref_now.strftime("%Y-%m-%d"))
    text = readme_path.read_text(encoding="utf-8")
    pattern = re.compile(rf"{re.escape(START_MARK)}.*?{re.escape(END_MARK)}", re.DOTALL)
    if not pattern.search(text):
        raise ValueError("Missing STATS markers in README.md.")

    updated = pattern.sub(f"{START_MARK}\n{block}\n{END_MARK}", text, count=1)
    readme_path.write_text(updated, encoding="utf-8")
    return argocd_apps, detected_services, active_repos


def main() -> int:
    token = os.environ.get("PROFILE_STATS_TOKEN", "").strip()
    owner = os.environ.get("GH_OWNER", "").strip()
    if not token:
        print("Missing PROFILE_STATS_TOKEN environment variable.", file=sys.stderr)
        return 1

    apps, services, repos = update_readme_content(pathlib.Path("README.md"), token, owner=owner)
    print(f"OK: {apps} ArgoCD apps, {services} services across {repos} active repos.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
