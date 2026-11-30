# Agentic data investigation

> **Status: work in progress.** This is an early version.

Investigates a change in a business metric with limited, read-only queries. The steps are rule based for now.

## Working now

- Read-only SQLite queries with a row limit and time limit
- Segment comparison between two periods
- Checks for missing and duplicated records before explaining a change
- A report that keeps evidence and unverified ideas separate

## Planned

- LLM-written queries through LangGraph
- Document retrieval with pgvector
- PostgreSQL and PySpark sources
- Labelled evaluation scenarios tracked in MLflow
- Review interface

## Run the tests

```
python -m unittest discover -s tests
```
