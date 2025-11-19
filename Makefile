.PHONY: help install test run clean docker-build docker-run lint

help:
	@echo "Log Analyzer - Makefile Commands"
	@echo ""
	@echo "install       - Install dependencies"
	@echo "test          - Run unit tests"
	@echo "run           - Run the analyzer (requires LOG_FILE variable)"
	@echo "clean         - Remove generated files and caches"
	@echo "docker-build  - Build Docker image"
	@echo "docker-run    - Run in Docker container"
	@echo "lint          - Run code linting"

install:
	pip install -r requirements.txt

test:
	python -m pytest tests/ -v --tb=short

run:
	@if [ -z "$(LOG_FILE)" ]; then \
		echo "Error: LOG_FILE variable is required"; \
		echo "Usage: make run LOG_FILE=/path/to/access.log"; \
		exit 1; \
	fi
	cd src && python analyzer.py $(LOG_FILE) $(ARGS)

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name ".coverage" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -f report.csv

docker-build:
	docker build -t log-analyzer:latest .

docker-run:
	@if [ -z "$(LOG_FILE)" ]; then \
		echo "Error: LOG_FILE variable is required"; \
		echo "Usage: make docker-run LOG_FILE=/path/to/access.log"; \
		exit 1; \
	fi
	docker run --rm -v $(LOG_FILE):/logs/access.log -v $(PWD)/output:/output log-analyzer:latest /logs/access.log -o /output/report.csv

lint:
	@command -v pylint >/dev/null 2>&1 || { echo "Installing pylint..."; pip install pylint; }
	pylint src/

format:
	@command -v black >/dev/null 2>&1 || { echo "Installing black..."; pip install black; }
	black src/ tests/

check:
	@command -v flake8 >/dev/null 2>&1 || { echo "Installing flake8..."; pip install flake8; }
	flake8 src/ tests/ --max-line-length=100
