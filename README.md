# Toofan Express

> Unified AI-Native Newspaper Automation Platform for Rajasthan Patrika

[![CI](https://github.com/sarthakdev143-lite/toofan-express/actions/workflows/ci.yml/badge.svg)](./.github/workflows/ci.yml)
[![Deploy](https://github.com/sarthakdev143-lite/toofan-express/actions/workflows/deploy.yml/badge.svg)](./.github/workflows/deploy.yml)

Toofan Express replaces the manual, QuarkXPress-centric newspaper production
workflow with an intelligent, agent-based automation pipeline that
orchestrates the entire lifecycle - from reporter submission to print-ready
PDF delivery and digital publishing.

## Quickstart

```bash
# 1. Start the infrastructure
docker-compose up -d postgres redis minio kafka

# 2. Run database migrations
make migrate

# 3. Seed dummy stories + admin user
make seed

# 4. Start all backend services (in another terminal)
make dev

# 5. Start the frontend (in another terminal)
cd frontend && npm install && npm run dev
```

Open http://localhost:3000 to see the dashboard.

## Architecture

```
+-------------------------------------------------------------------+
|                      PRESENTATION LAYER                            |
|  Reporter | Editorial Palette | Page Editor | Admin Panel         |
|                  Next.js 15 + Tailwind + dnd-kit                  |
+-------------------------------------------------------------------+
                                |
+-------------------------------------------------------------------+
|                       API GATEWAY LAYER                            |
|                NGINX Ingress + JWT Validation                      |
+-------------------------------------------------------------------+
                                |
+-------------------------------------------------------------------+
|                      MICROSERVICES LAYER                           |
|  M1 Content   M2 Editorial   M3 Layout     M4 Page                |
|  Intake       Palette        Engine       Editor                  |
|                                                                    |
|  M5 PDF/Quark M6 Routing     M7 Monitor   M8 Admin                |
|  Export                      & Alerts                             |
|                                                                    |
|  M9 Integration Gateway      M10 Agent Orchestrator (CrewAI)       |
|                  Python FastAPI Microservices                      |
+-------------------------------------------------------------------+
                                |
+-------------------------------------------------------------------+
|                    DATA & PERSISTENCE LAYER                        |
|  PostgreSQL 16 | Redis 7 | S3/MinIO | Apache Kafka                |
+-------------------------------------------------------------------+
                                |
+-------------------------------------------------------------------+
|                       INTEGRATION LAYER                            |
|  Patrika CMS | LayOutX | Quark XML | GMG/CTP Hotfolder            |
+-------------------------------------------------------------------+
```

## Repository Layout

```
toofan-express/
- .github/workflows/      CI/CD pipelines (GitHub Actions)
- docs/                   Architecture, API contract, deployment guides
- infra/
  - docker/               Dockerfiles, postgres/redis init scripts
  - k8s/                  Kubernetes manifests (deployments, services, ingress)
  - terraform/            EKS cluster + RDS + ElastiCache IaC
- packages/shared/        Shared Python library (models, config, clients)
- services/               10 FastAPI microservices (M1-M10)
  - content-intake/       M1 - Story submission, image upload
  - editorial-palette/    M2 - Scoring, prioritisation, assignment
  - layout-engine/        M3 - OR-Tools constraint solver
  - page-editor/          M4 - Drag-and-drop page canvas backend
  - pdf-export/           M5 - Paged.js PDF + Quark XML factory
  - routing/              M6 - Hotfolder delivery, digital publishing
  - monitoring/           M7 - Dashboards, alerts, analytics
  - admin/                M8 - Users, RBAC, audit logs
  - integration-gateway/  M9 - CMS / LayOutX abstraction (mock-first)
  - agent-orchestrator/   M10 - CrewAI swarm coordination
- frontend/               Next.js 15 app (Reporter / Palette / Editor / Admin)
- scripts/                Operational scripts (seed, migrate, smoke_test)
- tests/                  Cross-service integration tests
```

## Documentation

- [`docs/architecture.md`](docs/architecture.md) - High-level architecture overview
- [`docs/architecture-summary.md`](docs/architecture-summary.md) - Quick architecture summary
- [`docs/api-contract.md`](docs/api-contract.md) - External system integration contract
- [`docs/deployment.md`](docs/deployment.md) - Deployment and operations guide
- [`docs/integration.md`](docs/integration.md) - Integration patterns and switching from mock to real
- [`docs/operations.md`](docs/operations.md) - On-call runbook and DR procedures
- [`docs/observability.md`](docs/observability.md) - Metrics, logs, traces, alerts
- [`CHANGELOG.md`](CHANGELOG.md) - Release history

## Tech Stack

| Layer             | Technology                                |
|-------------------|-------------------------------------------|
| Frontend          | Next.js 15, Tailwind, Shadcn/ui, dnd-kit  |
| Backend           | Python 3.12, FastAPI, SQLAlchemy 2        |
| Layout Solver     | Google OR-Tools CP-SAT                    |
| PDF               | WeasyPrint + Ghostscript + veraPDF        |
| AI                | CrewAI + LangChain                        |
| Database          | PostgreSQL 16                             |
| Cache             | Redis 7                                   |
| Event Bus         | Apache Kafka                              |
| Storage           | AWS S3 / MinIO                            |
| Orchestration     | Kubernetes (EKS), Docker                  |
| IaC               | Terraform                                 |
| CI/CD             | GitHub Actions                            |
| Monitoring        | Prometheus + Grafana + ELK + Jaeger       |

## Development

```bash
# Lint
make lint

# Run all tests
make test

# Run a single service's tests
cd services/layout-engine && python -m pytest -q

# Run smoke test against running services
make smoke-test
```

## Branching Strategy

Simplified Git Flow:
- `main` - production-ready code
- `develop` - integration branch
- `feature/*`, `fix/*`, `chore/*`, `refactor/*` - short-lived branches off `develop`

Conventional Commits:
```
feat(scope): summary
fix(scope): summary
chore: summary
docs: summary
test: summary
refactor(scope): summary
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

## License

Proprietary - (c) Rajasthan Patrika. All rights reserved.
