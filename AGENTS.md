# RegTrace Agent Guidelines

## Purpose

RegTrace is a human-gated, multi-agent RAG system that traces RBI circular
changes from policy gaps to downstream impact. The system must preserve
evidence, expose uncertainty, and require explicit human approval before any
change is applied.

## Technology Stack

- Python 3.11
- LangGraph
- Ollama for the local LLM
- The Ollama model name must come from `.env`; do not hard-code or invent it
- BGE embeddings
- ChromaDB
- NetworkX
- SQLite
- Streamlit
- pytest

## Engineering Rules

- Use type hints throughout application code.
- Use Pydantic models for structured data, validation, and agent outputs.
- Keep modules small and focused; prefer clear boundaries over large files.
- Add a pytest test for every module.
- Keep domain-specific logic, schemas, rules, and data only under
  `domains/<name>/`.
- Load domain identity and file paths from `domains/<name>/config.yaml`;
  adding a conforming domain must not require domain-specific application
  code.
- Never invent, reconstruct, or paraphrase regulatory text as if it were
  sourced from an authority. Every regulatory statement must retain a source
  citation and provenance.
- The Dependency agent only reports potential impact. It must not recommend,
  prepare, or execute application changes.
- No change, data update, policy mapping, or downstream application action
  may be applied without explicit human approval.
- Preserve source links, document identifiers, excerpts, timestamps, and
  confidence or uncertainty where applicable.
- Surface unsupported claims and missing evidence instead of filling gaps.

## Workflow

- Work incrementally and verify changes with the smallest relevant pytest
  suite.
- Do not write application code unless the current task explicitly requests
  implementation.
- Keep generated artifacts, test fixtures, and domain data organized in
  appropriate modules and directories.

## Canonical File Map

- Maintain `FILEMAP.md` as the authoritative inventory of project files.
- Use the file names and locations listed in `FILEMAP.md`; do not introduce
  aliases or duplicate modules for the same responsibility.
- The implementation layout is:
  - `src/regtrace/core/`: `llm.py`, `schemas.py`, `domains.py`, `ingest.py`,
    `orchestrator.py`, `approval.py`, and `audit.py`
  - `src/regtrace/agents/`: `monitoring.py`, `extraction.py`,
    `policy_mapping.py`, `remediation.py`, and `dependency.py`
  - `src/regtrace/rag/`: `index.py` and `retrieve.py`
  - `src/regtrace/graph/`: `schema.md` and `build.py`
  - `src/regtrace/ui/`: `app.py`, `pages/`, and package entry code
  - `src/regtrace/__main__.py`: command-line package entry point
  - `domains/kyc/` and `domains/payment_auth/`: `config.yaml`,
    `manifest.csv`, `graph.yaml`, `policies/policy.md`, and
    `ground_truth/candidates.csv`
- A new domain configuration uses `name`, `display_name`, `description`, and
  relative `paths` for `manifest`, `graph`, `policy`, and `ground_truth`.
  - `eval/`: `retrieval_eval.py`, `extraction_eval.py`,
    `conflict_eval.py`, and `baselines.py`
  - `docs/`: `use_cases.md`, `dataflow.md`, `experiments.md`,
    `evaluation_protocol.md`, `error_analysis.md`, and `report_notes.md`
  - `scripts/`: `show_parsed.py` and `check_setup.py`
- For each application module, use a matching pytest file such as
  `tests/test_<module>.py`.
