.PHONY: ingest run test
ingest:
	python -m wh.ingest
run:
	python -m wh.pipeline
test:
	python -m pytest -q tests
