.PHONY: ingest query

ingest:
	python3 main.py ingest

query:
	@echo "Usage: make query QUESTION=\"your question here\""
	python3 main.py query "$(QUESTION)"
