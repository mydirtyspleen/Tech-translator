.PHONY: install install-dev test lint format typecheck clean run-api scan-demo docker-build docker-up docs

PYTHON := python3
PIP    := pip3
PYTEST := pytest
APP    := atom_platform.api.server:app

# ── Installation ──────────────────────────────────────────────────────────────
install:
	$(PIP) install -e .

install-dev:
	$(PIP) install -e ".[dev,ai]"

# ── Testing ───────────────────────────────────────────────────────────────────
test:
	$(PYTEST) tests/ -v --tb=short

test-coverage:
	$(PYTEST) tests/ -v --tb=short --cov=atom_platform --cov-report=term-missing --cov-report=html

test-fast:
	$(PYTEST) tests/ -x -q

# ── Code quality ──────────────────────────────────────────────────────────────
lint:
	ruff check atom_platform/ tests/

format:
	ruff format atom_platform/ tests/

typecheck:
	mypy atom_platform/ --ignore-missing-imports

# ── API server ────────────────────────────────────────────────────────────────
run-api:
	uvicorn $(APP) --host 0.0.0.0 --port 8000 --reload

run-api-prod:
	uvicorn $(APP) --host 0.0.0.0 --port 8000 --workers 4

# ── CLI usage ─────────────────────────────────────────────────────────────────
scan-self:
	$(PYTHON) -m atom_platform.cli.main scan . --output ./atom_output --export json html dot markdown graphml

scan-demo:
	$(PYTHON) -m atom_platform.cli.main scan ./demo/sample_repo --output ./atom_output --export json html dot markdown graphml

explain-demo:
	$(PYTHON) -m atom_platform.cli.main explain ./atom_output --top 5

metrics-demo:
	$(PYTHON) -m atom_platform.cli.main metrics ./atom_output

watch-demo:
	$(PYTHON) -m atom_platform.cli.main watch ./demo/sample_repo --debounce 1.0

# ── Docker ────────────────────────────────────────────────────────────────────
docker-build:
	docker build -t atom-platform:latest .

docker-up:
	docker-compose up --build

docker-down:
	docker-compose down

# ── Demo ──────────────────────────────────────────────────────────────────────
demo:
	$(PYTHON) demo/run_demo.py

# ── Cleanup ───────────────────────────────────────────────────────────────────
clean:
	rm -rf atom_output/ .atom_cache/ dist/ build/ *.egg-info __pycache__
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -name ".coverage" -delete 2>/dev/null || true

# ── Documentation ─────────────────────────────────────────────────────────────
docs:
	@echo "Documentation available in ./docs/"
	@ls docs/

help:
	@echo "ATOM_PLATFORM — available make targets:"
	@echo ""
	@echo "  install         Install runtime dependencies"
	@echo "  install-dev     Install with dev + AI extras"
	@echo "  test            Run full test suite"
	@echo "  test-coverage   Run tests with coverage report"
	@echo "  lint            Lint with ruff"
	@echo "  format          Auto-format with ruff"
	@echo "  typecheck       Run mypy"
	@echo "  run-api         Start FastAPI dev server"
	@echo "  scan-self       Scan this project"
	@echo "  scan-demo       Scan the demo repo"
	@echo "  explain-demo    Run explainability on demo output"
	@echo "  demo            Run the interactive demo script"
	@echo "  docker-up       Build and start with Docker Compose"
	@echo "  clean           Clean build artifacts"
