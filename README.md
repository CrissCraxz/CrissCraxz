# Christian Garcés

**DevOps · Data Engineering & Data Architecture**

Diseño y opero plataformas de datos reproducibles sobre Kubernetes: aprovisionamiento declarativo, GitOps, almacenamiento distribuido S3 con mínimo privilegio, seguridad, observabilidad y arquitecturas Lakehouse de extremo a extremo.

[Portafolio técnico (blog.tatocraxz.com)](https://blog.tatocraxz.com) · [Arquitectura](https://blog.tatocraxz.com/architecture/) · [Servicios](https://blog.tatocraxz.com/services/) · [LinkedIn](https://www.linkedin.com/in/chrisgarces)

---

## En qué trabajo

- **Plataforma de datos sobre Kubernetes (GitOps):** clúster k3s sobre Proxmox aprovisionado con Terraform y operado con ArgoCD (app-of-apps), almacenamiento S3 en Rook-Ceph (IAM, STS, cifrado y Object Lock), gestión de secretos con HashiCorp Vault, identidad OIDC/MFA con Authentik, CI/CD con Jenkins y observabilidad con Prometheus y Grafana.
- **mk-learning** *(código privado · [arquitectura y detalles](https://blog.tatocraxz.com/projects/mk-learning/))*: laboratorio técnico de ingeniería de datos sobre Kubernetes con entornos aislados por estudiante, reconciliador propio (namespaces, NetworkPolicies, cuotas y ciclo de vida), ejecutores efímeros con Spark Connect, ramas aisladas en Project Nessie sobre Apache Iceberg, Trino bajo demanda con auditoría/linaje hacia OpenMetadata y verificación automática contra resultado esperado (`PySpark`, `dbt`, `Great Expectations`, `Trino`).
- **Formación:** Ingeniero de Software (ESPOCH) y maestrante en Big Data y Ciencia de Datos (VIU, España).

---

## Stack técnico

| Capa | Tecnologías |
|---|---|
| **Infraestructura & GitOps** | Kubernetes (k3s), Proxmox, Terraform, Docker, ArgoCD, Traefik, Linux |
| **Lakehouse & Datos** | Apache Spark (Spark Connect), Apache Iceberg, Project Nessie, Trino, dbt, Rook-Ceph (S3), PostgreSQL |
| **Gobierno & Calidad** | OpenMetadata (catálogo, PII y linaje por columna), Great Expectations |
| **Seguridad & CI/CD** | HashiCorp Vault, Authentik (OIDC/MFA), Cloudflare Tunnel/Access, Jenkins, Trivy |
| **Observabilidad** | Prometheus, Grafana, PromQL, alertas y tableros como código |
| **Desarrollo & APIs** | Python, Django REST Framework (arquitectura hexagonal), SQL, TypeScript, Next.js |

---

## Actividad reciente (últimos 90 días)

<!-- STATS:START -->
> Actualizado automáticamente por GitHub Actions (2026-12-08 UTC · ventana 90 días · incluye repos privados, sin exponer nombres).

```text
Por área técnica (2 440 commits)
Plataformas de Datos, Lakehouse & APIs   █████████████░░░░░░░   62.5 %  (1 526)
Kubernetes, GitOps & Observabilidad      █████░░░░░░░░░░░░░░░   26.1 %  (638)
Portafolio, Diagramas & Documentación    ██░░░░░░░░░░░░░░░░░░    8.3 %  (202)
CI/CD & Pruebas E2E                      █░░░░░░░░░░░░░░░░░░░    3.0 %  (74)

Por tecnología real (1 377 archivos fuente en repos activos)
Python (Spark / Django / Ops)            ███████████░░░░░░░░░   56.4 %  (777)
TypeScript / Next.js                     █████░░░░░░░░░░░░░░░   26.0 %  (358)
Kubernetes / GitOps (YAML)               ███░░░░░░░░░░░░░░░░░   13.1 %  (180)
Bash / Shell                             █░░░░░░░░░░░░░░░░░░░    1.9 %  (26)
Docker                                   █░░░░░░░░░░░░░░░░░░░    1.3 %  (18)
CI/CD (Jenkins / Actions)                █░░░░░░░░░░░░░░░░░░░    0.7 %  (9)
Observabilidad (Grafana/Prom)            █░░░░░░░░░░░░░░░░░░░    0.7 %  (9)
```
<!-- STATS:END -->

---

## Repositorios y código

La mayor parte de mi trabajo activo vive en repositorios privados (infraestructura, pipelines CI/CD, pruebas de caja negra y `mk-learning`). El historial de contribuciones refleja ese trabajo diario; las decisiones técnicas, diagramas de arquitectura y servicios en operación están documentados públicamente en **[blog.tatocraxz.com](https://blog.tatocraxz.com)**.
