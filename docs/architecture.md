# Toofan Express — Architecture Overview

## 1. Architectural Vision

Toofan Express is a cloud-native, event-driven microservices platform that
orchestrates the entire newspaper production lifecycle. The architecture
prioritises:

- **Decoupling** — Each pipeline stage operates independently
- **Scalability** — Horizontal scaling per service based on load
- **Resilience** — Retries, circuit breakers, fallback mechanisms
- **Extensibility** — API-first design; every service exposes OpenAPI 3.0
- **Observability** — Structured logs, Prometheus metrics, distributed traces

## 2. Logical Layers

```
Presentation (Next.js 15)
    │
API Gateway (NGINX ingress + JWT validation)
    │
Microservices (FastAPI — M1..M10)
    │
Data Layer (PostgreSQL 16 / Redis 7 / S3 / Kafka)
    │
Integration Layer (CMS / LayOutX / Quark / GMG-CTP hotfolder)
```

## 3. Microservices

| ID  | Service               | Primary Responsibility                                  |
|-----|-----------------------|---------------------------------------------------------|
| M1  | content-intake        | Story submission, draft management, image upload        |
| M2  | editorial-palette     | Story listing, priority scoring, page assignment        |
| M3  | layout-engine         | OR-Tools constraint solver, page layout generation      |
| M4  | page-editor           | Drag-and-drop canvas backend, page locking, reverse sync|
| M5  | pdf-export            | Paged.js PDF generation, Quark XML export, preflight    |
| M6  | routing               | Hotfolder delivery, digital publishing webhook          |
| M7  | monitoring            | Real-time dashboards, alerts, analytics                 |
| M8  | admin                 | User management, RBAC, audit logs                       |
| M9  | integration-gateway   | CMS / LayOutX abstraction with mock-first strategy      |
| M10 | agent-orchestrator    | CrewAI swarm coordination, fallback handling            |

## 4. Agentic AI Layer

Eight agents cooperate via Kafka events:

- **Ingester** — fetches and cleans CMS data
- **Scorer** — applies rules engine, computes priority
- **LayoutSolver** — runs OR-Tools, emits page layouts
- **PreviewRenderer** — generates HTML/CSS preview
- **Validator** — runs preflight checks
- **Monitor** — tracks progress, detects bottlenecks
- **Sync** — pushes reverse updates to CMS
- **Fallback** — handles automation failures, alerts humans

## 5. Data Flow (End-to-End)

1. Reporter submits story → M1 ingests → M9 fetches from CMS
2. M2 scores and prioritises → editor overrides if needed
3. Editor assigns story to page → M3 solves layout constraints
4. M4 renders preview → editor tweaks via drag-and-drop
5. Editor finalises → M5 runs preflight, generates PDF + Quark XML
6. M6 delivers PDF to hotfolder, M7 logs completion
7. M9 reverse-syncs final coordinates back to CMS

## 6. Deployment

- **Container Orchestration:** Kubernetes (EKS or on-prem)
- **CI/CD:** GitHub Actions → ECR → ArgoCD
- **Infra-as-Code:** Terraform
- **Monitoring:** Prometheus + Grafana
- **Logging:** ELK stack
