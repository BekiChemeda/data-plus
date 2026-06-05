# DataPlus Makefile
# Common developer and ops commands. Run `make help` for a list.

COMPOSE := docker compose

.PHONY: help up down logs build migrate makemigration seed test backend-test \
        frontend-build dev-backend dev-frontend install-backend

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

up: ## Start all services (db, backend, frontend) with build
	$(COMPOSE) up --build -d
	@echo "Frontend: http://localhost:8080   API docs: http://localhost:8000/docs"

down: ## Stop and remove all services
	$(COMPOSE) down

logs: ## Tail logs from all services
	$(COMPOSE) logs -f

build: ## Build all images
	$(COMPOSE) build

migrate: ## Apply database migrations inside the backend container
	$(COMPOSE) exec backend alembic upgrade head

makemigration: ## Autogenerate a migration (usage: make makemigration m="message")
	$(COMPOSE) exec backend alembic revision --autogenerate -m "$(m)"

seed: ## Seed admin user + sample dataset
	$(COMPOSE) exec backend python -m app.seed

test: backend-test ## Run the full test suite

backend-test: ## Run backend tests inside the container
	$(COMPOSE) exec backend pytest

frontend-build: ## Type-check and build the frontend
	cd frontend && npm run build

# --- Local (non-docker) development helpers ---

install-backend: ## Create venv and install backend deps locally
	cd backend && python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

dev-backend: ## Run the backend locally with reload
	cd backend && . .venv/bin/activate && uvicorn app.main:app --reload

dev-frontend: ## Run the Vite dev server locally
	cd frontend && npm run dev
