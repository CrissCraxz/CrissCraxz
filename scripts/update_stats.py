"""Actualiza el bloque STATS del README con agregados anónimos de los últimos 90 días."""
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

TOPIC_TO_AREA = {
    "area-k8s": "Kubernetes, GitOps & Observabilidad",
    "area-data": "Plataformas de Datos, Lakehouse & APIs",
    "area-ci": "CI/CD & Pruebas E2E",
    "area-docs": "Portafolio, Diagramas & Documentación",
}

LANG_TO_AREA = {
    "HCL": "Kubernetes, GitOps & Observabilidad",
    "Shell": "Kubernetes, GitOps & Observabilidad",
    "Dockerfile": "Kubernetes, GitOps & Observabilidad",
    "Makefile": "Kubernetes, GitOps & Observabilidad",
    "Python": "Plataformas de Datos, Lakehouse & APIs",
    "SQL": "Plataformas de Datos, Lakehouse & APIs",
    "PLpgSQL": "Plataformas de Datos, Lakehouse & APIs",
    "Jupyter Notebook": "Plataformas de Datos, Lakehouse & APIs",
    "TypeScript": "Portafolio, Diagramas & Documentación",
    "JavaScript": "Portafolio, Diagramas & Documentación",
    "TeX": "Portafolio, Diagramas & Documentación",
    "CSS": "Portafolio, Diagramas & Documentación",
    "HTML": "Portafolio, Diagramas & Documentación",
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


def classify_area(topics: list[str], languages: dict[str, int]) -> str:
    for topic in topics:
        mapped = TOPIC_TO_AREA.get(topic.lower())
        if mapped:
            return mapped
    if languages:
        top_lang = max(languages.items(), key=lambda kv: kv[1])[0]
        mapped = LANG_TO_AREA.get(top_lang)
        if mapped:
            return mapped
    return "Plataformas de Datos, Lakehouse & APIs"


def render_bars(items: list[tuple[str, float]], width: int = 20) -> list[str]:
    lines: list[str] = []
    for label, pct in items:
        filled = max(1 if pct > 0 else 0, round(pct / 100 * width))
        bar = "█" * filled + "░" * (width - filled)
        lines.append(f"{label:<40} {bar}  {pct:5.1f} %")
    return lines


def build_block(area_commits: dict[str, int], lang_bytes: dict[str, int], today: str) -> str:
    total_commits = sum(area_commits.values())
    total_bytes = sum(lang_bytes.values())

    area_rows = [
        (name, (cnt / total_commits * 100.0) if total_commits else 0.0)
        for name, cnt in sorted(area_commits.items(), key=lambda kv: -kv[1])
        if cnt > 0
    ]

    sorted_langs = sorted(lang_bytes.items(), key=lambda kv: -kv[1])
    top_langs = sorted_langs[:5]
    rest_bytes = sum(v for _, v in sorted_langs[5:])
    if rest_bytes > 0:
        top_langs.append(("Otros", rest_bytes))
    lang_rows = [
        (name, (cnt / total_bytes * 100.0) if total_bytes else 0.0)
        for name, cnt in top_langs
        if cnt > 0
    ]

    lines = [
        f"> Actualizado automáticamente por GitHub Actions ({today} UTC · ventana {WINDOW_DAYS} días · solo totales agregados, incluye repos privados).",
        "",
        "```text",
        f"Por área técnica ({total_commits:,} commits)".replace(",", " "),
        *render_bars(area_rows),
        "",
        "Por lenguaje (repos activos)",
        *render_bars(lang_rows),
        "```",
    ]
    return "\n".join(lines)


def update_readme_content(
    readme_path: pathlib.Path,
    token: str,
    owner: str = "",
    getter: Callable[[str, str], Any] = gh_get,
    now: dt.datetime | None = None,
) -> tuple[int, int]:
    """Recalcula los totales anónimos y reemplaza únicamente el bloque entre STATS:START y STATS:END."""
    ref_now = now or dt.datetime.now(dt.UTC)
    since_iso = (ref_now - dt.timedelta(days=WINDOW_DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    owner_lower = owner.strip().lower()

    area_commits: dict[str, int] = {}
    lang_bytes: dict[str, int] = {}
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
        langs_raw = getter(f"/repos/{full_name}/languages", token)
        langs = langs_raw if isinstance(langs_raw, dict) else {}
        topics = [str(t) for t in (repo.get("topics") or [])]

        area = classify_area(topics, langs)
        area_commits[area] = area_commits.get(area, 0) + commits
        for lang, nbytes in langs.items():
            if isinstance(nbytes, int) and nbytes > 0:
                lang_bytes[lang] = lang_bytes.get(lang, 0) + nbytes

    block = build_block(area_commits, lang_bytes, ref_now.strftime("%Y-%m-%d"))
    text = readme_path.read_text(encoding="utf-8")
    pattern = re.compile(rf"{re.escape(START_MARK)}.*?{re.escape(END_MARK)}", re.DOTALL)
    if not pattern.search(text):
        raise ValueError("No se encontraron los marcadores STATS en README.md.")

    updated = pattern.sub(f"{START_MARK}\n{block}\n{END_MARK}", text, count=1)
    readme_path.write_text(updated, encoding="utf-8")
    return sum(area_commits.values()), active_repos


def main() -> int:
    token = os.environ.get("PROFILE_STATS_TOKEN", "").strip()
    owner = os.environ.get("GH_OWNER", "").strip()
    if not token:
        print("Falta la variable PROFILE_STATS_TOKEN.", file=sys.stderr)
        return 1

    total_commits, active_repos = update_readme_content(pathlib.Path("README.md"), token, owner=owner)
    print(f"OK: {total_commits} commits agregados en {active_repos} repos activos.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
