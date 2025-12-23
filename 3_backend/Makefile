.PHONY: help setup install run test clean lint format

help:
	@echo "Comandos disponibles:"
	@echo "  make setup    - Configurar entorno de desarrollo"
	@echo "  make install  - Instalar dependencias"
	@echo "  make run      - Ejecutar servidor de desarrollo"
	@echo "  make test     - Ejecutar tests"
	@echo "  make lint     - Verificar código con flake8"
	@echo "  make format   - Formatear código con black"
	@echo "  make clean    - Limpiar archivos temporales"

setup:
	@bash setup.sh

install:
	@pip install --upgrade pip
	@pip install -r requirements.txt
	@pip install -r requirements-dev.txt

run:
	@bash start.sh

test:
	@bash run_tests.sh

lint:
	@flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	@flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics

format:
	@black . --line-length=120
	@isort .

clean:
	@find . -type f -name '*.pyc' -delete
	@find . -type d -name '__pycache__' -delete
	@find . -type d -name '*.egg-info' -delete
	@rm -rf .pytest_cache
	@rm -rf htmlcov
	@rm -rf .coverage
	@echo "✅ Archivos temporales eliminados"
