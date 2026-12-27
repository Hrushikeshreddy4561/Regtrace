# RegTrace Progress

## Status

Project initialized. Governance and engineering instructions are documented;
application implementation has not started.

## Completed

- [x] Defined the project purpose and human-gated traceability requirement.
- [x] Added repository-level agent guidelines in `AGENTS.md`.
- [x] Documented the required Python, agent, retrieval, storage, graph,
  UI, and testing technologies.
- [x] Established code organization and evidence-handling rules.
- [x] Created the initial `src`, `domains`, `tests`, `eval`, `docs`, and
  `scripts` directory structure.
- [x] Added Windows setup documentation and environment configuration
  examples.
- [x] Selected `llama3.2:3b` as the initial CPU-friendly Ollama default for
  the 16 GB RAM Windows host.
- [x] Added the typed Ollama JSON wrapper in
  `src/regtrace/core/llm.py`, including temperature 0, Pydantic validation,
  retries, and call logging.
- [x] Added and passed focused smoke tests for successful JSON generation and
  retry failure handling.
- [x] Added `FILEMAP.md` as the canonical project file inventory.
- [x] Added the canonical file layout to `AGENTS.md`.
- [x] Added Pydantic models for circulars, obligations, policy clauses,
  findings, rewrites, impact items, decisions, and pipeline state.
- [x] Added validation for circular paragraph and policy clause references,
  including exact source evidence checks.
- [x] Added and passed schema validation tests.
- [x] Extended schemas for the four use cases: gap clause assessments, sourced
  optional rewrite dates, compliant no-action invariants, explicit evaluation
  states, impact paths, and review states. Approval workflow implementation
  remains deferred.
- [x] Documented schema roles and intended agent handoffs with a synthetic KYC
  example and Mermaid diagram in `docs/dataflow.md`.
- [x] Added a YAML-driven domain loader and configurations for KYC and payment
  authorization; new domains can be discovered from configuration alone.

## In Progress

- [ ] Install dependencies and verify the local Windows environment.
- [ ] Define domain boundaries under `domains/<name>/`.

## Next

- [ ] Add configuration loading for the Ollama model name from `.env`.
- [ ] Define Pydantic contracts for regulatory documents, gaps, impacts,
  and human decisions.
- [ ] Add the first small modules and a corresponding pytest test for each.
- [ ] Implement the LangGraph workflow only after the module contracts are
  established.
- [ ] Add the Streamlit review and approval interface after backend behavior
  is test-covered.
