.PHONY: install verify clean

install:
	pip install -e .

verify:
	python scripts/run_all_graphs.py

clean:
	rm -rf build dist *.egg-info src/*.egg-info
	find . -name __pycache__ -type d -exec rm -rf {} +
