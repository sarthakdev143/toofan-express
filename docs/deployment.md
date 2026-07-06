# Toofan Express — Deployment Guide

## Local Development

```bash
# Start PostgreSQL, Redis, MinIO, Kafka
docker-compose up -d postgres redis minio kafka

# Run migrations
make migrate

# Start all services (in separate terminals or via tmux)
make dev

# Start frontend
cd frontend && npm run dev
```

## Production Deployment

### Prerequisites

- Kubernetes 1.29+ cluster
- kubectl configured
- Terraform 1.6+
- Docker registry credentials

### Steps

1. **Provision infra:** `cd infra/terraform && terraform apply`
2. **Build images:** `make docker-build`
3. **Push to registry:** `make docker-push`
4. **Apply k8s manifests:** `kubectl apply -f infra/k8s/`
5. **Run migrations:** `kubectl exec deploy/admin -- alembic upgrade head`
6. **Smoke test:** `make smoke-test`

## Shadow Mode

Toofan Express runs in **Shadow Mode** during Weeks 5–6:

- All production data is mirrored to a staging environment
- Generated PDFs are NOT delivered to the press hotfolder
- Operators compare AI-generated layouts against manual Quark layouts
- Discrepancies are logged and fed back into the rules engine

## Rollback

```bash
# Rollback a single service
kubectl rollout undo deploy/layout-engine

# Rollback the entire platform
kubectl apply -f infra/k8s/previous-tag-overlay/
```
