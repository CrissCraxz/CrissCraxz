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
_Pendiente de la primera ejecución de GitHub Actions._
<!-- STATS:END -->

---

## Repositorios y código

La mayor parte de mi trabajo activo vive en repositorios privados (infraestructura GitOps, pipelines CI/CD, pruebas de caja negra y `mk-learning`). Los inventarios de servicios y métricas anteriores se generan directamente desde los repositorios activos; la arquitectura detallada, diagramas y fichas técnicas de operación están publicados en **[blog.tatocraxz.com](https://blog.tatocraxz.com)**.
