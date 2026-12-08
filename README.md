# Christian Garcés

**DevOps · Data Engineering & Data Architecture**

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
  CP -.->|"k3s cluster"| GPU -.->|"k3s cluster"| Data
```

### 2. CI/CD, Docker Server Registry & ArgoCD GitOps

```mermaid
flowchart LR
  GH["GitHub: Source · GitOps · Actions"] -->|"CI trigger"| Jenkins["Jenkins CI/CD: Lint · SAST · Trivy · E2E"]
  GH -->|"GitOps"| Argo["ArgoCD: App-of-Apps (35 apps)"]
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

- **Kubernetes Data Platform, CI/CD & Docker Server:** end-to-end delivery from GitHub through Jenkins CI/CD pipelines (lint, SAST, Trivy scans, and black-box E2E tests) pushing digest-pinned images to a private Docker Server registry (also hosting isolated web/API runtimes) and ArgoCD GitOps (app-of-apps) reconciling a 3-node Proxmox + Terraform k3s cluster, Rook-Ceph S3 (IAM, STS, encryption, Object Lock), HashiCorp Vault, Authentik OIDC/MFA, and Prometheus/Grafana observability.
- **mk-learning** *(private codebase · [architecture & technical deep dive](https://blog.tatocraxz.com/projects/mk-learning/))*: hands-on data engineering lab on Kubernetes with per-student isolated namespaces, custom in-cluster reconciler (quotas, NetworkPolicies, and PodSecurity), ephemeral Spark Connect executors, isolated Project Nessie branches over Apache Iceberg, on-demand Trino with query auditing and column-level lineage to OpenMetadata, and automated grading against expected outcomes (`PySpark`, `dbt`, `Great Expectations`, `Trino`).
- **Education:** B.Eng. in Software Engineering (ESPOCH) and M.Sc. candidate in Big Data & Data Science (VIU, Spain).

---

## Deployed Platform & Verified Activity

<!-- STATS:START -->
> Automatically updated by GitHub Actions (2026-12-08 UTC · 35 ArgoCD apps · 16 deployed services detected · 2,440 commits across 15 active repos in the last 90 days, private included with no repo names exposed).

### Deployed Services (detected from GitOps manifests & source trees)

| Layer | Service (technical write-up) | Operational role | Artifacts |
|---|---|---|---:|
| Infra & GitOps | [Kubernetes (k3s)](https://blog.tatocraxz.com/services/kubernetes-k3s/) | 3-node cluster, ResourceQuotas, NetworkPolicies, and PodSecurity | 35 |
| Infra & GitOps | [ArgoCD (GitOps)](https://blog.tatocraxz.com/services/argocd-gitops/) | Declarative app-of-apps deployment and self-healing sync | 41 |
| Storage | [Rook-Ceph (S3)](https://blog.tatocraxz.com/services/ceph-rook/) | Distributed S3 with IAM, STS, encryption, and Object Lock | 18 |
| Security | [HashiCorp Vault](https://blog.tatocraxz.com/services/vault/) | Dynamic secrets and Ceph encryption (zero secrets in Git) | 15 |
| Security | [Authentik (SSO/MFA)](https://blog.tatocraxz.com/services/authentik-sso/) | OIDC identity, MFA, and blueprints as code | 26 |
| Security | [Cloudflare Tunnel/Access](https://blog.tatocraxz.com/services/cloudflare/) | Zero open router ports, Access policies, and WAF | 5 |
| Lakehouse | [Apache Spark / Connect](https://blog.tatocraxz.com/services/apache-spark/) | Distributed processing with ephemeral executors on k3s | 9 |
| Lakehouse | [Apache Iceberg & Nessie](https://blog.tatocraxz.com/services/project-nessie/) | ACID tables and Git-like branching catalog with CEL rules | 17 |
| Lakehouse | [Trino](https://blog.tatocraxz.com/services/trino/) | Federated SQL engine with query audit and column-level lineage | 14 |
| BI & Analytics | [Apache Superset](https://blog.tatocraxz.com/services/superset/) | Gold-layer business dashboards over Trino + SSO | 8 |
| Streaming | [Redpanda (Kafka)](https://blog.tatocraxz.com/services/redpanda-streaming/) | Kafka-compatible real-time event ingestion | 10 |
| Orchestration | [Apache Airflow](https://blog.tatocraxz.com/services/apache-airflow/) | KubernetesExecutor DAGs with one isolated pod per task | 6 |
| Governance | [OpenMetadata](https://blog.tatocraxz.com/services/openmetadata/) | Data catalog, PII tags, and automated column-level lineage | 16 |
| MLOps | [MLflow & MLServer](https://blog.tatocraxz.com/services/mlflow-mlserver/) | Model registry on Ceph S3 and REST inference serving | 9 |
| CI/CD | [Jenkins & CI/CD](https://blog.tatocraxz.com/services/jenkins-cicd/) | Pipelines as code (lint, SAST, Trivy scans, and E2E suites) | 13 |
| Observability | [Prometheus & Grafana](https://blog.tatocraxz.com/services/prometheus-grafana/) | Cluster metrics, dashboards, and promtool-validated alerts | 21 |

### Activity & Real Technology Stack (last 90 days)

```text
By technical area (2,440 commits)
Data Platforms, Lakehouse & APIs         █████████████░░░░░░░   62.5 %  (1,526)
Kubernetes, GitOps & Observability       █████░░░░░░░░░░░░░░░   26.1 %  (638)
Portfolio, Diagrams & Documentation      ██░░░░░░░░░░░░░░░░░░    8.3 %  (202)
CI/CD & End-to-End Testing               █░░░░░░░░░░░░░░░░░░░    3.0 %  (74)

By real technology (1,377 source files across active repos)
Python (Spark / Django / Ops)            ███████████░░░░░░░░░   56.4 %  (777)
TypeScript / Next.js                     █████░░░░░░░░░░░░░░░   26.0 %  (358)
Kubernetes / GitOps (YAML)               ███░░░░░░░░░░░░░░░░░   13.1 %  (180)
Bash / Shell                             █░░░░░░░░░░░░░░░░░░░    1.9 %  (26)
Docker                                   █░░░░░░░░░░░░░░░░░░░    1.3 %  (18)
CI/CD (Jenkins / Actions)                █░░░░░░░░░░░░░░░░░░░    0.7 %  (9)
Observability (Grafana/Prom)             █░░░░░░░░░░░░░░░░░░░    0.7 %  (9)
```
<!-- STATS:END -->

---

## Repositories & Code

Most of my active engineering work lives in private repositories (GitOps infrastructure, CI/CD pipelines, black-box E2E suites, and `mk-learning`). The service inventory and 90-day activity metrics above are computed automatically from active repositories; architecture diagrams and detailed operational write-ups are published at **[blog.tatocraxz.com](https://blog.tatocraxz.com)**.
