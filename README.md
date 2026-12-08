# Christian Garcés

**DevOps · Data Engineering & Data Architecture**

Diseño y opero plataformas de datos reproducibles sobre Kubernetes: aprovisionamiento declarativo, GitOps, almacenamiento distribuido S3 con mínimo privilegio, seguridad, observabilidad y arquitecturas Lakehouse de extremo a extremo.

[Portafolio técnico (blog.tatocraxz.com)](https://blog.tatocraxz.com) · [Arquitectura](https://blog.tatocraxz.com/architecture/) · [Servicios](https://blog.tatocraxz.com/services/) · [LinkedIn](https://www.linkedin.com/in/chrisgarces)

---

## Arquitectura desplegada

```mermaid
flowchart LR
  Edge["Cloudflare Tunnel & Access · Authentik SSO/MFA"] --> Cluster["Kubernetes (k3s) · ArgoCD GitOps · HashiCorp Vault"]
  Cluster --> Lake["Rook-Ceph (S3 IAM/STS) · Apache Iceberg · Project Nessie"]
  Lake --> Compute["Apache Spark Connect · Trino · dbt & Great Expectations"]
  Compute --> Flow["Redpanda · Apache Airflow · Apache Superset · MLflow & MLServer"]
  Cluster --> Gov["OpenMetadata · Jenkins CI/CD · Prometheus & Grafana"]
```

## En qué trabajo

- **Plataforma de datos sobre Kubernetes (GitOps):** clúster k3s de 3 nodos sobre Proxmox aprovisionado con Terraform y operado con ArgoCD (app-of-apps), almacenamiento S3 en Rook-Ceph (IAM, STS, cifrado y Object Lock), gestión de secretos con HashiCorp Vault, identidad OIDC/MFA con Authentik, CI/CD con Jenkins y observabilidad con Prometheus y Grafana.
- **mk-learning** *(código privado · [arquitectura y detalles](https://blog.tatocraxz.com/projects/mk-learning/))*: laboratorio técnico de ingeniería de datos sobre Kubernetes con entornos aislados por estudiante, reconciliador propio (namespaces, NetworkPolicies, cuotas y ciclo de vida), ejecutores efímeros con Spark Connect, ramas aisladas en Project Nessie sobre Apache Iceberg, Trino bajo demanda con auditoría/linaje hacia OpenMetadata y verificación automática contra resultado esperado (`PySpark`, `dbt`, `Great Expectations`, `Trino`).
- **Formación:** Ingeniero de Software (ESPOCH) y maestrante en Big Data y Ciencia de Datos (VIU, España).

---

## Plataforma desplegada y actividad verificada

<!-- STATS:START -->
> Actualizado automáticamente por GitHub Actions (2026-12-08 UTC · 35 apps ArgoCD · 16 servicios desplegados detectados · 2 440 commits en 15 repos activos últimos 90 días, privados incluidos sin exponer nombres).

### Servicios desplegados (detectados en GitOps y código)

| Capa | Servicio (ficha técnica) | Qué resuelve en operación | Artefactos |
|---|---|---|---:|
| Infra & GitOps | [Kubernetes (k3s)](https://blog.tatocraxz.com/services/kubernetes-k3s/) | Clúster 3 nodos, cuotas, NetworkPolicy y PodSecurity | 35 |
| Infra & GitOps | [ArgoCD (GitOps)](https://blog.tatocraxz.com/services/argocd-gitops/) | Despliegue declarativo app-of-apps y auto-reconciliación | 41 |
| Almacenamiento | [Rook-Ceph (S3)](https://blog.tatocraxz.com/services/ceph-rook/) | S3 distribuido con IAM, STS, cifrado y Object Lock | 18 |
| Seguridad | [HashiCorp Vault](https://blog.tatocraxz.com/services/vault/) | Secretos dinámicos y cifrado (cero secretos en Git) | 15 |
| Seguridad | [Authentik (SSO/MFA)](https://blog.tatocraxz.com/services/authentik-sso/) | Identidad OIDC, MFA y blueprints como código | 26 |
| Seguridad | [Cloudflare Tunnel/Access](https://blog.tatocraxz.com/services/cloudflare/) | Publicación sin puertos abiertos, Access y WAF | 5 |
| Lakehouse | [Apache Spark / Connect](https://blog.tatocraxz.com/services/apache-spark/) | Procesamiento distribuido con ejecutores efímeros en k3s | 9 |
| Lakehouse | [Apache Iceberg & Nessie](https://blog.tatocraxz.com/services/project-nessie/) | Tablas ACID y catálogo con ramas tipo Git y reglas CEL | 17 |
| Lakehouse | [Trino](https://blog.tatocraxz.com/services/trino/) | Motor SQL federado con auditoría y linaje por columna | 14 |
| BI & Analítica | [Apache Superset](https://blog.tatocraxz.com/services/superset/) | Dashboards sobre tablas oro vía Trino + SSO | 8 |
| Streaming | [Redpanda (Kafka)](https://blog.tatocraxz.com/services/redpanda-streaming/) | Ingesta en tiempo real compatible con Kafka | 10 |
| Orquestación | [Apache Airflow](https://blog.tatocraxz.com/services/apache-airflow/) | DAGs en Kubernetes con un pod aislado por tarea | 6 |
| Gobierno | [OpenMetadata](https://blog.tatocraxz.com/services/openmetadata/) | Catálogo, etiquetas PII y linaje automático por columna | 16 |
| MLOps | [MLflow & MLServer](https://blog.tatocraxz.com/services/mlflow-mlserver/) | Registro de modelos en Ceph y serving como API | 9 |
| CI/CD | [Jenkins & CI/CD](https://blog.tatocraxz.com/services/jenkins-cicd/) | Pipelines como código (lint, SAST, Trivy y pruebas E2E) | 13 |
| Observabilidad | [Prometheus & Grafana](https://blog.tatocraxz.com/services/prometheus-grafana/) | Métricas del clúster, dashboards y alertas con promtool | 21 |

### Actividad y tecnologías reales (últimos 90 días)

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

La mayor parte de mi trabajo activo vive en repositorios privados (infraestructura GitOps, pipelines CI/CD, pruebas de caja negra y `mk-learning`). Los inventarios de servicios y métricas anteriores se generan directamente desde los repositorios activos; la arquitectura detallada, diagramas y fichas técnicas de operación están publicados en **[blog.tatocraxz.com](https://blog.tatocraxz.com)**.
