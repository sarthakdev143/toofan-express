.PHONY: help up down dev build test lint migrate seed clean docker-build docker-push

help: ## Show this help
        @grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

up: ## Start infra (postgres, redis, minio, kafka)
        docker-compose up -d postgres redis minio kafka
        @echo "Waiting for services to be healthy..."
        @sleep 5

down: ## Stop all containers
        docker-compose down

dev: up ## Run all backend services with hot reload
        docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

build: ## Build all service images
        docker-compose build

test: ## Run pytest across all services
        @for svc in services/*/; do                 echo "=== Testing $$svc ===";                 (cd $$svc && python -m pytest -q) || exit 1;         done

lint: ## Run ruff + mypy
        ruff check packages services
        mypy packages services

migrate: ## Run database migrations
        @for svc in services/*/; do                 if [ -f "$$svc/alembic.ini" ]; then                         echo "=== Migrating $$svc ===";                         (cd $$svc && alembic upgrade head) || exit 1;                 fi;         done

seed: ## Seed dummy stories, ads, users
        python scripts/seed.py

clean: ## Remove build artifacts and caches
        find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
        find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
        rm -rf .ruff_cache .mypy_cache

docker-build: ## Build and tag all images for registry
        docker-compose -f docker-compose.yml -f docker-compose.prod.yml build

docker-push: docker-build ## Push images to ECR
        @for svc in content-intake editorial-palette layout-engine page-editor pdf-export routing monitoring admin integration-gateway agent-orchestrator; do                 docker tag toofan/$$svc:latest $$REGISTRY/toofan/$$svc:latest;                 docker push $$REGISTRY/toofan/$$svc:latest;         done

smoke-test: ## Run smoke tests against staging
        python scripts/smoke_test.py
