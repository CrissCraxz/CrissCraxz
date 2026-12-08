"""Actualiza el bloque STATS del README con áreas técnicas (commits) y tecnologías reales (árbol git)."""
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

OBS_PARTS = frozenset({"grafana", "dashboards", "prometheus", "alerts", "alerting", "rules"})

TOPIC_TO_AREA = {
    "area-k8s": "Kubernetes, GitOps & Observabilidad",
    "area-data": "Plataformas de Datos, Lakehouse & APIs",
    "area-ci": "CI/CD & Pruebas E2E",
    "area-docs": "Portafolio, Diagramas & Documentación",
}

TECH_TO_AREA = {
    "Kubernetes / GitOps (YAML)": "Kubernetes, GitOps & Observabilidad",
    "Terraform (HCL)": "Kubernetes, GitOps & Observabilidad",
    "Observabilidad (Grafana/Prom)": "Kubernetes, GitOps & Observabilidad",
    "Bash / Shell": "Kubernetes, GitOps & Observabilidad",
    "Docker": "Kubernetes, GitOps & Observabilidad",
    "CI/CD (Jenkins / Actions)": "CI/CD & Pruebas E2E",
    "TypeScript / Next.js": "Portafolio, Diagramas & Documentación",
    "Python (Spark / Django / Ops)": "Plataformas de Datos, Lakehouse & APIs",
    "SQL / dbt": "Plataformas de Datos, Lakehouse & APIs",
}

EXT_TO_TECH = {
    ".tf": "Terraform (HCL)",
    ".tfvars": "Terraform (HCL)",
    ".yaml": "Kubernetes / GitOps (YAML)",
    ".yml": "Kubernetes / GitOps (YAML)",
    ".py": "Python (Spark / Django / Ops)",
    ".ts": "TypeScript / Next.js",
    ".tsx": "TypeScript / Next.js",
    ".mts": "TypeScript / Next.js",
    ".sql": "SQL / dbt",
    ".sqlx": "SQL / dbt",
    ".sh": "Bash / Shell",
}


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


def count_recent_commits(
    full_name: str,
    since_iso: str,
    token: str,
    getter: Callable[[str, str], Any] = gh_get,
) -> int:
    total = 0
    qs = urllib.parse.urlencode({"since": since_iso, "per_page": 100})
    for page in range(1, 21):
        try:
            batch = getter(f"/repos/{full_name}/commits?{qs}&page={page}", token)
        except urllib.error.HTTPError as exc:
            if exc.code in (404, 409):
                return total
            raise
        if not isinstance(batch, list) or not batch:
            break
        total += len(batch)
        if len(batch) < 100:
            break
    return total


def classify_path(rel_path: str) -> str | None:
    """Clasifica una ruta del repo en su tecnología real, ignorando artefactos generados."""
    p = pathlib.PurePosixPath(rel_path)
    parts_low = [part.lower() for part in p.parts]
    if any(part in SKIP_DIRS for part in p.parts):
        return None
    low = p.name.lower()
    if low == "package-lock.json" or low.endswith((".min.js", ".min.css")):
        return None
    if low.startswith(("dockerfile", "docker-compose")) or low.endswith(".dockerfile"):
        return "Docker"
    if low.startswith("jenkinsfile") or low == "job.yaml" or ".github/workflows/" in rel_path.lower():
        return "CI/CD (Jenkins / Actions)"
    ext = p.suffix.lower()
    if ext in (".tf", ".tfvars"):
        return "Terraform (HCL)"
    if ext in (".yaml", ".yml", ".json") and any(part in OBS_PARTS for part in parts_low):
        return "Observabilidad (Grafana/Prom)"
    return EXT_TO_TECH.get(ext)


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


def classify_area(topics: list[str], repo_techs: dict[str, int]) -> str:
    for topic in topics:
        mapped = TOPIC_TO_AREA.get(topic.lower())
        if mapped:
            return mapped
    if repo_techs:
        top_tech = max(repo_techs.items(), key=lambda kv: (kv[1], kv[0]))[0]
        return TECH_TO_AREA.get(top_tech, "Plataformas de Datos, Lakehouse & APIs")
    return "Plataformas de Datos, Lakehouse & APIs"


def render_bars(items: dict[str, int], total: int, width: int = 20) -> list[str]:
    lines: list[str] = []
    for label, count in sorted(items.items(), key=lambda kv: (-kv[1], kv[0])):
        if count <= 0:
            continue
        pct = (count / total * 100.0) if total else 0.0
        filled = max(1 if pct > 0 else 0, round(pct / 100 * width))
        bar = "█" * filled + "░" * (width - filled)
        cnt_fmt = f"{count:,}".replace(",", " ")
        lines.append(f"{label:<40} {bar}  {pct:5.1f} %  ({cnt_fmt})")
    return lines


def build_block(area_commits: dict[str, int], tech_counts: dict[str, int], today: str) -> str:
    total_commits = sum(area_commits.values())
    total_files = sum(tech_counts.values())
    commits_fmt = f"{total_commits:,}".replace(",", " ")
    files_fmt = f"{total_files:,}".replace(",", " ")

    lines = [
        f"> Actualizado automáticamente por GitHub Actions ({today} UTC · ventana {WINDOW_DAYS} días · incluye repos privados, sin exponer nombres).",
        "",
        "```text",
        f"Por área técnica ({commits_fmt} commits)",
        *render_bars(area_commits, total_commits),
        "",
        f"Por tecnología real ({files_fmt} archivos fuente en repos activos)",
        *render_bars(tech_counts, total_files),
        "```",
    ]
    return "\n".join(lines)


def update_readme_content(
    readme_path: pathlib.Path,
    token: str,
    owner: str = "",
    getter: Callable[[str, str], Any] = gh_get,
    now: dt.datetime | None = None,
) -> tuple[int, int, int]:
    """Recalcula áreas y tecnologías reales desde árboles git y reemplaza el bloque STATS."""
    ref_now = now or dt.datetime.now(dt.UTC)
    since_iso = (ref_now - dt.timedelta(days=WINDOW_DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    owner_lower = owner.strip().lower()

    area_commits: dict[str, int] = {}
    tech_counts: dict[str, int] = {}
    active_repos = 0

    for repo in list_owner_repos(token, getter=getter):
        if repo.get("archived") or repo.get("fork"):
            continue
        if owner_lower and str(repo.get("name", "")).lower() == owner_lower:
            continue
        pushed_at = str(repo.get("pushed_at") or "")
        if pushed_at and pushed_at < since_iso:
            continue

        full_name = str(repo["full_name"])
        commits = count_recent_commits(full_name, since_iso, token, getter=getter)
        if commits <= 0:
            continue

        active_repos += 1
        default_branch = str(repo.get("default_branch") or "main")
        repo_techs: dict[str, int] = {}
        for rel_path in list_tree_paths(full_name, default_branch, token, getter=getter):
            tech = classify_path(rel_path)
            if tech:
                repo_techs[tech] = repo_techs.get(tech, 0) + 1
                tech_counts[tech] = tech_counts.get(tech, 0) + 1

        topics = [str(t) for t in (repo.get("topics") or [])]
        area = classify_area(topics, repo_techs)
        area_commits[area] = area_commits.get(area, 0) + commits

    block = build_block(area_commits, tech_counts, ref_now.strftime("%Y-%m-%d"))
    text = readme_path.read_text(encoding="utf-8")
    pattern = re.compile(rf"{re.escape(START_MARK)}.*?{re.escape(END_MARK)}", re.DOTALL)
    if not pattern.search(text):
        raise ValueError("No se encontraron los marcadores STATS en README.md.")

    updated = pattern.sub(f"{START_MARK}\n{block}\n{END_MARK}", text, count=1)
    readme_path.write_text(updated, encoding="utf-8")
    return sum(area_commits.values()), sum(tech_counts.values()), active_repos


def main() -> int:
    token = os.environ.get("PROFILE_STATS_TOKEN", "").strip()
    owner = os.environ.get("GH_OWNER", "").strip()
    if not token:
        print("Falta la variable PROFILE_STATS_TOKEN.", file=sys.stderr)
        return 1

    total_commits, total_files, active_repos = update_readme_content(pathlib.Path("README.md"), token, owner=owner)
    print(f"OK: {total_commits} commits y {total_files} archivos en {active_repos} repos activos.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
