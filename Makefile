.PHONY: help install run test up down
help:            ## Show this help
	@grep -E '^[a-z-]+:.*##' Makefile | awk -F':.*## ' '{printf "  %-10s %s\n", $$1, $$2}'
install:         ## Install dependencies
	pip install -r requirements.txt
run:             ## Run the console (demo mode if no INCIDENT_API_URL)
	uvicorn app.main:app --port 8100 --reload
test:            ## Run tests
	pytest -v
up:              ## Run the full system (tracker + console) in Docker
	docker compose up --build
down:            ## Stop the system
	docker compose down
