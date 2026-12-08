"""Actualiza el bloque STATS del README midiendo tecnologías reales desde el árbol git."""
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

EXT_TO_TECH = {
    ".tf": "Terraform (HCL)",
    ".tfvars": "Terraform (HCL)",
    ".yaml": "Kubernetes / GitOps (YAML)",
    ".yml": "Kubernetes / GitOps (YAML)",
    ".py": "Python",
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
    if any(part in SKIP_DIRS for part in p.parts):
        return None
    low = p.name.lower()
    if low == "package-lock.json" or low.endswith((".min.js", ".min.css")):
        return None
    if low.startswith(("dockerfile", "docker-compose")) or low.endswith(".dockerfile"):
        return "Docker"
    if low.startswith("jenkinsfile"):
        return "Jenkins / CI"
    return EXT_TO_TECH.get(p.suffix.lower())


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


def build_block(tech_counts: dict[str, int], total_commits: int, today: str) -> str:
    total_files = sum(tech_counts.values())
    rows: list[str] = []
    width = 20
    for tech, count in sorted(tech_counts.items(), key=lambda kv: (-kv[1], kv[0])):
        if count <= 0:
            continue
        pct = (count / total_files * 100.0) if total_files else 0.0
        filled = max(1 if pct > 0 else 0, round(pct / 100 * width))
        bar = "█" * filled + "░" * (width - filled)
        rows.append(f"{tech:<30} {bar}  {pct:5.1f} %  ({count})")

    commits_fmt = f"{total_commits:,}".replace(",", " ")
    files_fmt = f"{total_files:,}".replace(",", " ")
    lines = [
        f"> Actualizado automáticamente por GitHub Actions ({today} UTC · últimos {WINDOW_DAYS} días · {commits_fmt} commits en repos activos, privados incluidos).",
        "",
        "```text",
        f"Tecnologías en repos activos ({files_fmt} archivos fuente)",
        *rows,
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
    """Recalcula tecnologías reales desde árboles git y reemplaza únicamente el bloque STATS."""
    ref_now = now or dt.datetime.now(dt.UTC)
    since_iso = (ref_now - dt.timedelta(days=WINDOW_DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    owner_lower = owner.strip().lower()

    tech_counts: dict[str, int] = {}
    total_commits = 0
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
        total_commits += commits
        default_branch = str(repo.get("default_branch") or "main")
        for rel_path in list_tree_paths(full_name, default_branch, token, getter=getter):
            tech = classify_path(rel_path)
            if tech:
                tech_counts[tech] = tech_counts.get(tech, 0) + 1

    block = build_block(tech_counts, total_commits, ref_now.strftime("%Y-%m-%d"))
    text = readme_path.read_text(encoding="utf-8")
    pattern = re.compile(rf"{re.escape(START_MARK)}.*?{re.escape(END_MARK)}", re.DOTALL)
    if not pattern.search(text):
        raise ValueError("No se encontraron los marcadores STATS en README.md.")

    updated = pattern.sub(f"{START_MARK}\n{block}\n{END_MARK}", text, count=1)
    readme_path.write_text(updated, encoding="utf-8")
    return total_commits, sum(tech_counts.values()), active_repos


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
