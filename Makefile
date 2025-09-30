# Makefile for Voice Analysis Tool

.PHONY: help install test test-ui test-unit test-integration test-coverage clean lint format

# Default target
help:
	@echo "Available targets:"
	@echo "  install          Install dependencies"
	@echo "  test             Run all tests"
	@echo "  test-ui          Run UI tests"
	@echo "  test-unit        Run unit tests"
	@echo "  test-integration Run integration tests"
	@echo "  test-coverage    Run tests with coverage"
	@echo "  clean            Clean up test artifacts"
	@echo "  lint             Run linting"
	@echo "  format           Format code"

# Installation
install:
	pip install -r requirements.txt
	pip install -r requirements-test.txt

# Testing
test: test-ui test-unit test-integration

test-ui:
	python run_ui_tests.py --coverage

test-unit:
	pytest tests/ -k "not ui" -v

test-integration:
	pytest tests/ -m integration -v

test-coverage:
	python run_ui_tests.py --coverage --parallel

# Cleanup
clean:
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf test-results.xml
	rm -rf __pycache__/
	find . -name "*.pyc" -delete
	find . -name "*.pyo" -delete
	find . -name "*.pyd" -delete
	find . -name "__pycache__" -type d -exec rm -rf {} +

# Linting and formatting
lint:
	flake8 newui/ tests/
	pylint newui/ tests/

format:
	black newui/ tests/
	isort newui/ tests/

# CI/CD
ci-test:
	xvfb-run -a python run_ui_tests.py --coverage --parallel

# Development
dev-install:
	pip install -r requirements.txt
	pip install -r requirements-test.txt
	pip install -r requirements-dev.txt

# Quick test (for development)
quick-test:
	python run_ui_tests.py tests/ui/test_auth_dialog.py