.PHONY: test lint demo

test:
	python3 -m pytest

lint:
	python3 -m ruff check workflowforge tests

demo:
	python3 -m http.server 8125 --directory docs

