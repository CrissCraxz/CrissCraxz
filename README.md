# Christian Garcés

**DevOps · Data Engineering & Data Architecture**

I design and operate reproducible data platforms on Kubernetes: declarative provisioning, GitOps, least-privilege distributed S3 storage, security, observability, and end-to-end Lakehouse architectures.

[Technical portfolio (blog.tatocraxz.com)](https://blog.tatocraxz.com) · [Architecture](https://blog.tatocraxz.com/architecture/) · [Services](https://blog.tatocraxz.com/services/) · [LinkedIn](https://www.linkedin.com/in/chrisgarces)

---

## Deployed Architecture

```mermaid
flowchart LR
  Edge["Cloudflare Tunnel & Access · Authentik SSO/MFA"] --> Cluster["Kubernetes (k3s) · ArgoCD GitOps · HashiCorp Vault"]
  Cluster --> Lake["Rook-Ceph (S3 IAM/STS) · Apache Iceberg · Project Nessie"]
  Lake --> Compute["Apache Spark Connect · Trino · dbt & Great Expectations"]
  Compute --> Flow["Redpanda · Apache Airflow · Apache Superset · MLflow & MLServer"]
  Cluster --> Gov["OpenMetadata · Jenkins CI/CD · Prometheus & Grafana"]
```

## What I Build & Operate

- **Kubernetes Data Platform (GitOps):** 3-node k3s cluster on Proxmox provisioned with Terraform and reconciled via ArgoCD (app-of-apps), distributed S3 storage on Rook-Ceph (IAM, STS, encryption, and Object Lock), HashiCorp Vault secrets management, Authentik OIDC/MFA identity, Jenkins CI/CD pipelines, and Prometheus/Grafana observability.
- **mk-learning** *(private codebase · [architecture & technical deep dive](https://blog.tatocraxz.com/projects/mk-learning/))*: hands-on data engineering lab on Kubernetes with per-student isolated namespaces, custom in-cluster reconciler (quotas, NetworkPolicies, and PodSecurity), ephemeral Spark Connect executors, isolated Project Nessie branches over Apache Iceberg, on-demand Trino with query auditing and column-level lineage to OpenMetadata, and automated grading against expected outcomes (`PySpark`, `dbt`, `Great Expectations`, `Trino`).
- **Education:** B.Eng. in Software Engineering (ESPOCH) and M.Sc. candidate in Big Data & Data Science (VIU, Spain).

---

## Deployed Platform & Verified Activity

<!-- STATS:START -->
_Pending first GitHub Actions run._
<!-- STATS:END -->

---

## Repositories & Code

Most of my active engineering work lives in private repositories (GitOps infrastructure, CI/CD pipelines, black-box E2E suites, and `mk-learning`). The service inventory and 90-day activity metrics above are computed automatically from active repositories; architecture diagrams and detailed operational write-ups are published at **[blog.tatocraxz.com](https://blog.tatocraxz.com)**.
