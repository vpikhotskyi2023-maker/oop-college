.PHONY: install test unit integration coverage html xml clean

install:
	poetry install

test:
	poetry run pytest -v

unit:
	poetry run pytest -m unit -v

integration:
	poetry run pytest -m integration -v

coverage:
	poetry run pytest --cov=app --cov-report=term-missing --cov-fail-under=90

html:
	poetry run pytest --cov=app --cov-report=html

xml:
	poetry run pytest --cov=app --cov-report=xml

clean:
	rm -rf .pytest_cache htmlcov .coverage coverage.xml
