# Christian Garcés

**DevOps & Data Platform Engineer · Data Engineering**

I design and operate reproducible data platforms on Kubernetes: declarative provisioning, GitOps, least-privilege distributed S3 storage, security, observability, and end-to-end Lakehouse architectures.

[Technical portfolio (blog.tatocraxz.com)](https://blog.tatocraxz.com) · [Architecture](https://blog.tatocraxz.com/architecture/) · [Services](https://blog.tatocraxz.com/services/) · [LinkedIn](https://www.linkedin.com/in/chrisgarces)

---

## Deployed Architecture

### 1. Proxmox VE & Kubernetes (3 Nodes)

```mermaid
flowchart LR
  subgraph N1["Proxmox Node 1 · Control"]
    Dev["dev-lab (LXC): Terraform · Git · Ops"]
    CP["k3s Control-Plane (VM): ArgoCD · Vault · RBAC"]
    Dev -->|"Terraform"| CP
  end
  subgraph N2["Proxmox Node 2 · GPU"]
    GPU["k3s GPU Worker (LXC): Jenkins · Spark · ML · GPU"]
  end
  subgraph N3["Proxmox Node 3 · Data"]
    DockerSrv["Docker Server (LXC): Private Registry · Web Apps"]
    Data["k3s Data Worker (VM): Rook-Ceph S3 · Lakehouse"]
    DockerSrv -->|"images"| Data
  end
  CP -.->|"k3s cluster"| GPU
  CP -.->|"k3s cluster"| Data
```

### 2. CI/CD, Docker Server Registry & ArgoCD GitOps

```mermaid
flowchart LR
  GH["GitHub: Source · GitOps · Actions"] -->|"CI trigger"| Jenkins["Jenkins CI/CD: Lint · SAST · Trivy · E2E"]
  GH -->|"GitOps"| Argo["ArgoCD: App-of-Apps (1 root + 34 apps)"]
  Jenkins -->|"push scanned images"| Reg["Docker Server: Private Registry & Web"]
  Reg -->|"pull digest-pinned images"| K3s["Kubernetes (k3s): 3-Node Cluster"]
  Argo -->|"reconcile manifests"| K3s
```

### 3. Data Platform, Apps & Governance

```mermaid
flowchart LR
  Edge["Cloudflare & Authentik: Tunnel · Access · OIDC/MFA"] -->|"auth"| Plat["Kubernetes & Vault: Sandboxes · Secrets"]
  Plat -->|"S3"| Lake["Rook-Ceph · Iceberg · Nessie"]
  Plat -->|"audit & metrics"| Gov["OpenMetadata · Prometheus · Grafana"]
  Plat -->|"run"| Eng["Spark · Trino · Redpanda · Airflow"]
  Lake -->|"tables"| Eng
  Eng -->|"gold"| BI["Superset · MLflow · MLServer"]
```

## What I Build & Operate

- **Kubernetes Data Platform, CI/CD & Docker Server:** end-to-end delivery from GitHub through Jenkins CI/CD pipelines (lint, SAST, Trivy scans, and black-box E2E tests) pushing digest-pinned images to a private Docker Server registry (also hosting isolated web/API runtimes) and ArgoCD GitOps (app-of-apps) reconciling a 3-node Proxmox + Terraform k3s cluster (VMs for Control-Plane and Data isolation; LXC for the GPU worker), Rook-Ceph S3 (IAM, STS, encryption, Object Lock), HashiCorp Vault, Authentik OIDC/MFA, and Prometheus/Grafana observability.
- **mk-learning** *(private codebase · [architecture & technical deep dive](https://blog.tatocraxz.com/projects/mk-learning/))*: multi-tenant hands-on data engineering platform on Kubernetes implementing per-student namespace isolation (custom in-cluster reconciler, ResourceQuotas, NetworkPolicies, and PodSecurity), Write-Audit-Publish over Apache Iceberg and Project Nessie branches, ephemeral Spark Connect executors, a federated analytical/semantic SQL layer on Trino with query auditing and column-level lineage to OpenMetadata, and automated outcome validation (`PySpark`, `dbt`, `Great Expectations`, `Trino`).
- **Cloud Portability:** built on portable open-source and CNCF standards (Kubernetes, Terraform, S3 IAM/STS, OIDC, Iceberg, Trino, Prometheus) that map directly to managed AWS (EKS, S3, Glue/Athena), Azure (AKS, ADLS, Fabric), or GCP (GKE, GCS, BigQuery/Dataproc) environments.
- **Education:** B.Eng. in Software Engineering (ESPOCH) and M.Sc. candidate in Big Data & Data Science (VIU, Spain).

---

## Deployed Platform

<!-- STATS:START -->
> Automatically updated by GitHub Actions (2026-12-09 UTC · 35 ArgoCD Application manifests · 16 platform services mapped from GitOps manifests and active repositories, private included with no repo names exposed).

### Platform Services (mapped from GitOps manifests & source trees)

| Layer | Service (technical write-up) | Operational role |
|---|---|---|
| Infra & GitOps | [Kubernetes (k3s)](https://blog.tatocraxz.com/services/kubernetes-k3s/) | 3-node cluster, ResourceQuotas, NetworkPolicies, and PodSecurity |
| Infra & GitOps | [ArgoCD (GitOps)](https://blog.tatocraxz.com/services/argocd-gitops/) | Declarative app-of-apps deployment and self-healing sync |
| Storage | [Rook-Ceph (S3)](https://blog.tatocraxz.com/services/ceph-rook/) | Distributed S3 with IAM, STS, encryption, and Object Lock |
| Security | [HashiCorp Vault](https://blog.tatocraxz.com/services/vault/) | Dynamic secrets and Ceph encryption (zero secrets in Git) |
| Security | [Authentik (SSO/MFA)](https://blog.tatocraxz.com/services/authentik-sso/) | OIDC identity, MFA, and blueprints as code |
| Security | [Cloudflare Tunnel/Access](https://blog.tatocraxz.com/services/cloudflare/) | Zero open router ports, Access policies, and WAF |
| Lakehouse | [Apache Spark / Connect](https://blog.tatocraxz.com/services/apache-spark/) | Distributed processing with ephemeral executors on k3s |
| Lakehouse | [Apache Iceberg & Nessie](https://blog.tatocraxz.com/services/project-nessie/) | ACID tables and Git-like branching catalog with CEL rules |
| Lakehouse | [Trino](https://blog.tatocraxz.com/services/trino/) | Federated SQL engine with query audit and column-level lineage |
| BI & Analytics | [Apache Superset](https://blog.tatocraxz.com/services/superset/) | Gold-layer business dashboards over Trino + SSO |
| Streaming | [Redpanda (Kafka)](https://blog.tatocraxz.com/services/redpanda-streaming/) | Kafka-compatible real-time event ingestion |
| Orchestration | [Apache Airflow](https://blog.tatocraxz.com/services/apache-airflow/) | KubernetesExecutor DAGs with one isolated pod per task |
| Governance | [OpenMetadata](https://blog.tatocraxz.com/services/openmetadata/) | Data catalog, PII tags, and automated column-level lineage |
| MLOps | [MLflow & MLServer](https://blog.tatocraxz.com/services/mlflow-mlserver/) | Model registry on Ceph S3 and REST inference serving |
| CI/CD | [Jenkins & CI/CD](https://blog.tatocraxz.com/services/jenkins-cicd/) | Pipelines as code (lint, SAST, Trivy scans, and E2E suites) |
| Observability | [Prometheus & Grafana](https://blog.tatocraxz.com/services/prometheus-grafana/) | Cluster metrics, dashboards, and promtool-validated alerts |
<!-- STATS:END -->

---

## Repositories & Code

Production platforms—including `mk-learning` (deployed in closed beta at **[learning.tatocraxz.com](https://learning.tatocraxz.com)**)—along with GitOps infrastructure, CI/CD pipelines, black-box E2E suites, and hardened container images are proprietary and maintained in private repositories. The deployed service inventory above is generated automatically from active repositories; architecture diagrams, design decisions, and operational write-ups are published at **[blog.tatocraxz.com](https://blog.tatocraxz.com)**.

