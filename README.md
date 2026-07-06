# Toofan Express

Unified AI-Native Newspaper Automation Platform for Rajasthan Patrika.

Toofan Express replaces the manual, QuarkXPress-centric production line with
an intelligent, agent-based automation pipeline that orchestrates the entire
newspaper production lifecycle — from reporter submission to print-ready PDF
delivery and digital publishing.

## Repository Layout

```
toofan-express/
├── .github/workflows/      CI/CD pipelines (GitHub Actions)
├── docs/                   Architecture, API contract, deployment guides
├── infra/                  Docker, Kubernetes, Terraform
├── packages/shared/        Shared Python library (models, config, clients)
├── services/               10 FastAPI microservices (M1–M10)
│   ├── content-intake/     M1 — Story submission, image upload
│   ├── editorial-palette/  M2 — Scoring, prioritisation, assignment
│   ├── layout-engine/      M3 — OR-Tools constraint solver
│   ├── page-editor/        M4 — Drag-and-drop page canvas backend
│   ├── pdf-export/         M5 — Paged.js PDF + Quark XML factory
│   ├── routing/            M6 — Hotfolder delivery, digital publishing
│   ├── monitoring/         M7 — Dashboards, alerts, analytics
│   ├── admin/              M8 — Users, RBAC, audit logs
│   ├── integration-gateway/ M9 — CMS / LayOutX abstraction
│   └── agent-orchestrator/ M10 — CrewAI swarm coordination
├── frontend/               Next.js 15 app (Reporter / Palette / Editor / Admin)
└── scripts/                Operational scripts (seed, migrate, etc.)
```

## Quick Start

```bash
# Start the full stack locally
make up

# Run database migrations
make migrate

# Seed dummy stories and ads
make seed

# Open the frontend at http://localhost:3000
```

## Documentation

- `docs/architecture.md` — High-level architecture overview
- `docs/api-contract.md` — External system integration contract
- `docs/deployment.md` — Deployment and operations guide

## License

Proprietary — © Rajasthan Patrika. All rights reserved.
