# Toofan Express - Architecture Summary

## At a Glance

Toofan Express is a cloud-native, event-driven microservices platform that
automates the entire newspaper production lifecycle for Rajasthan Patrika -
from reporter submission to print-ready PDF delivery.

```
10 microservices | 9 AI agents | 8 events | 6 datastores | 4 frontend apps
```

## Key Innovations

1. **Constraint-based layout engine** (OR-Tools) eliminates manual geometry coding.
   Falls back to first-fit-decreasing heuristic if solver times out.

2. **Mock-first integration strategy** lets development proceed without waiting
   for external API docs. Switching to real APIs is a 1-day transformer update.

3. **Reverse sync** closes the data drift loop - editorial changes propagate
   back to the CMS automatically when a page is finalised.

4. **Agentic AI swarm** (CrewAI) coordinates 7 specialised agents, with
   human override at every stage and automatic fallback on failure.

5. **Shadow Mode deployment** builds trust by running parallel to the existing
   manual Quark workflow before full cutover.

## Architecture Layers

```
Presentation Layer    | Next.js 15 + Tailwind + Shadcn + dnd-kit + Zustand
API Gateway Layer     | NGINX ingress + JWT validation + rate limiting
Microservices Layer   | 10 FastAPI services (M1-M10)
AI Orchestration      | 7 CrewAI agents coordinated via Kafka events
Data Layer            | PostgreSQL 16, Redis 7, S3/MinIO, Kafka
Integration Layer     | CMS, LayOutX, Quark, GMG/CTP hotfolder
```

## Tech Stack

- **Frontend:** Next.js 15, Tailwind, Shadcn/ui, dnd-kit, Zustand
- **Backend:** Python 3.12, FastAPI, SQLAlchemy 2, Pydantic 2
- **Solver:** Google OR-Tools CP-SAT
- **PDF:** WeasyPrint + Ghostscript + veraPDF
- **AI:** CrewAI + LangChain
- **DB:** PostgreSQL 16, Redis 7
- **Queue:** Apache Kafka (with in-process fallback for dev)
- **Storage:** AWS S3 / MinIO
- **Container:** Docker, Kubernetes (EKS)
- **IaC:** Terraform
- **CI/CD:** GitHub Actions
- **Monitoring:** Prometheus + Grafana + ELK + Jaeger

## Module Map

| ID  | Service                | Port | Key APIs                                    |
|-----|------------------------|------|---------------------------------------------|
| M1  | content-intake         | 8001 | POST /stories, POST /images                 |
| M2  | editorial-palette      | 8002 | GET /palette/stories, POST /assign          |
| M3  | layout-engine          | 8003 | POST /layout/solve, POST /layout/reflow     |
| M4  | page-editor            | 8004 | GET /pages, PATCH /components, SSE /events  |
| M5  | pdf-export             | 8005 | POST /export/pdf, POST /export/quark        |
| M6  | routing                | 8006 | POST /delivery/hotfolder, POST /digital     |
| M7  | monitoring             | 8007 | GET /dashboard, GET /alerts                 |
| M8  | admin                  | 8008 | POST /auth/login, GET /users, GET /audit    |
| M9  | integration-gateway    | 8009 | GET /cms/stories, GET /layoutx/ads          |
| M10 | agent-orchestrator     | 8010 | GET /agents, POST /run                      |

## Event Topics

```
toofan.story.submitted      - M1 emits after reporter submission
toofan.story.scored         - M2 emits after priority scoring
toofan.story.assigned       - M2 emits when editor assigns to page
toofan.page.layout_requested - M10 emits to trigger solver
toofan.page.laid_out        - M3 emits after successful solve
toofan.page.edited          - M4 emits on manual override
toofan.page.finalised       - M4 emits when editor approves
toofan.pdf.exported         - M5 emits after successful PDF generation
toofan.preflight.failed     - M5 emits on preflight critical failure
toofan.hotfolder.delivered  - M6 emits after SMB copy success
toofan.cms.reverse_synced   - M10 emits after CMS placement update
toofan.agent.fallback       - M10 emits when an agent fails
```

## Deployment Topology

- **Production:** AWS EKS (ap-south-1), 3 AZs, 3-20 worker nodes
- **Database:** RDS PostgreSQL 16 Multi-AZ (RPO 5min, RTO 60s)
- **Cache:** ElastiCache Redis 7 (1 primary + 1 replica)
- **Storage:** S3 with versioning + lifecycle policies
- **CDN:** CloudFront for digital editions
- **DNS:** Route53 + cert-manager for SSL

## Roadmap (Post-v1)

1. Multi-edition templating system
2. AI-powered headline suggestion
3. Auto-tagging of stories via NLP
4. Real-time collaborative editing (OT algorithm)
5. Mobile reporter app (React Native)
