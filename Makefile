.PHONY: up down test api
up:
	docker compose up --build

down:
	docker compose down

test:
	pytest -q

api:
	uvicorn app.main:app --reload --port 8001
