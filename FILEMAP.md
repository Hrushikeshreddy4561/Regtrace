# RegTrace File Map

| file | purpose | main functions | depends on | tested by | status |
|---|---|---|---|---|---|
| `AGENTS.md` | Repository engineering and governance rules | N/A | N/A | N/A | done |
| `PROGRESS.md` | Project status and next work | N/A | N/A | N/A | done |
| `FILEMAP.md` | Canonical file and responsibility inventory | N/A | N/A | N/A | done |
| `README.md` | Windows setup and project overview | N/A | `.env.example`, `requirements.txt` | N/A | done |
| `requirements.txt` | Python dependencies | N/A | N/A | N/A | done |
| `.env.example` | Local Ollama, model, embedding, and database settings | N/A | N/A | N/A | done |
| `.gitignore` | Exclude environments, secrets, caches, and local data | N/A | N/A | N/A | done |
| `src/regtrace/__init__.py` | Package marker | N/A | N/A | N/A | done |
| `src/regtrace/__main__.py` | Package command-line entry point | `main()` | core, graph, ui | `tests/test_main.py` | planned |
| `src/regtrace/core/__init__.py` | Core package marker | N/A | N/A | N/A | done |
| `src/regtrace/core/llm.py` | Ollama JSON LLM wrapper | `OllamaLLM`, `OllamaCallError` | `.env`, Pydantic, httpx | `tests/test_llm.py` | done |
| `src/regtrace/core/schemas.py` | Shared Pydantic contracts for cited findings, rewrites, review state, evaluation status, and impact paths | `Circular`, `Obligation`, `PolicyClause`, `Finding`, `Rewrite`, `ImpactItem`, `Decision`, `PipelineState` | Pydantic | `tests/test_schemas.py` | done |
| `src/regtrace/core/domains.py` | Discover and load domains from YAML without domain-specific code | `DomainLoader.load()`, `DomainLoader.load_all()` | PyYAML, Pydantic, `domains/*/config.yaml` | `tests/test_domains.py` | done |
| `src/regtrace/core/ingest.py` | Document parsing and ingestion orchestration | planned ingest functions | schemas, domains, rag | `tests/test_ingest.py` | planned |
| `src/regtrace/core/orchestrator.py` | Coordinates multi-agent workflow state | planned orchestration functions | LangGraph, agents, schemas | `tests/test_orchestrator.py` | planned |
| `src/regtrace/core/approval.py` | Human approval gates and decision handling | planned approval functions | schemas, audit | `tests/test_approval.py` | planned |
| `src/regtrace/core/audit.py` | Audit trail and provenance persistence | planned audit functions | SQLite, schemas | `tests/test_audit.py` | planned |
| `src/regtrace/agents/monitoring.py` | Detect and schedule circular monitoring | planned monitoring functions | llm, ingest, schemas | `tests/test_monitoring.py` | planned |
| `src/regtrace/agents/extraction.py` | Extract changes and evidence from circular text | planned extraction functions | llm, schemas, rag | `tests/test_extraction.py` | planned |
| `src/regtrace/agents/policy_mapping.py` | Map extracted changes to policy gaps | planned mapping functions | llm, schemas, domains | `tests/test_policy_mapping.py` | planned |
| `src/regtrace/agents/remediation.py` | Generate proposed remediation candidates | planned remediation functions | llm, schemas, approval | `tests/test_remediation.py` | planned |
| `src/regtrace/agents/dependency.py` | Report downstream impact only | planned impact-report functions | NetworkX, schemas, rag | `tests/test_dependency.py` | planned |
| `src/regtrace/rag/index.py` | Build and update the ChromaDB/BGE index | planned indexing functions | BGE, ChromaDB, ingest | `tests/test_index.py` | planned |
| `src/regtrace/rag/retrieve.py` | Retrieve evidence with provenance | planned retrieval functions | ChromaDB, BGE, schemas | `tests/test_retrieve.py` | planned |
| `src/regtrace/graph/schema.md` | LangGraph workflow and state documentation | N/A | N/A | N/A | planned |
| `src/regtrace/graph/build.py` | Construct the LangGraph workflow | planned graph builder | LangGraph, agents, orchestrator | `tests/test_build.py` | planned |
| `src/regtrace/ui/app.py` | Streamlit application entry | planned app entry function | core, graph, ui/pages | `tests/test_app.py` | planned |
| `src/regtrace/ui/pages/` | Streamlit human-review pages | planned page modules | app, core, schemas | `tests/test_ui_pages.py` | planned |
| `domains/kyc/config.yaml` | KYC domain configuration | N/A | config loader | `tests/test_domains.py` | done |
| `domains/kyc/manifest.csv` | KYC source-document manifest | N/A | ingest | `tests/test_ingest.py` | planned |
| `domains/kyc/graph.yaml` | KYC policy and dependency graph | N/A | NetworkX, dependency agent | `tests/test_dependency.py` | planned |
| `domains/kyc/policies/policy.md` | Human-curated KYC policies | N/A | policy_mapping, ground truth | `tests/test_policy_mapping.py` | planned |
| `domains/kyc/ground_truth/candidates.csv` | KYC evaluation candidates | N/A | eval modules | `eval/*_eval.py` | planned |
| `domains/payment_auth/config.yaml` | Payment authorization domain configuration | N/A | config loader | `tests/test_domains.py` | done |
| `domains/payment_auth/manifest.csv` | Payment authorization source-document manifest | N/A | ingest | `tests/test_ingest.py` | planned |
| `domains/payment_auth/graph.yaml` | Payment authorization policy and dependency graph | N/A | NetworkX, dependency agent | `tests/test_dependency.py` | planned |
| `domains/payment_auth/policies/policy.md` | Human-curated payment authorization policies | N/A | policy_mapping, ground truth | `tests/test_policy_mapping.py` | planned |
| `domains/payment_auth/ground_truth/candidates.csv` | Payment authorization evaluation candidates | N/A | eval modules | `eval/*_eval.py` | planned |
| `eval/retrieval_eval.py` | Measure retrieval quality | planned retrieval evaluation functions | retrieve, ground truth | `pytest tests/test_retrieve.py eval/retrieval_eval.py` | planned |
| `eval/extraction_eval.py` | Measure extraction accuracy | planned extraction evaluation functions | extraction, ground truth | `pytest tests/test_extraction.py eval/extraction_eval.py` | planned |
| `eval/conflict_eval.py` | Detect conflicts and unsupported conclusions | planned conflict evaluation functions | schemas, llm, ground truth | `pytest tests/test_schemas.py eval/conflict_eval.py` | planned |
| `eval/baselines.py` | Define evaluation baselines | planned baseline functions | eval datasets | `pytest eval/baselines.py` | planned |
| `docs/use_cases.md` | Human-gated use cases and expected schema outcomes | N/A | Pydantic contracts | N/A | done |
| `docs/dataflow.md` | Schema-by-schema agent handoffs with a synthetic KYC example and Mermaid diagram | N/A | core schemas, agent roles | N/A | done |
| `docs/experiments.md` | Experiment plans and observations | N/A | eval | N/A | planned |
| `docs/evaluation_protocol.md` | Evaluation methodology and gates | N/A | eval, ground truth | N/A | planned |
| `docs/error_analysis.md` | Failure classification and analysis | N/A | eval, audit | N/A | planned |
| `docs/report_notes.md` | Report writing notes and findings | N/A | docs, eval | N/A | planned |
| `scripts/show_parsed.py` | Inspect parsed circular or policy output | planned CLI entry | ingest, schemas | `tests/test_ingest.py` | planned |
| `scripts/check_setup.py` | Check Python, `.env`, Ollama, and dependencies | planned setup-check functions | `.env`, Ollama | `tests/test_check_setup.py` | planned |
| `tests/test_llm.py` | Test the Ollama LLM wrapper | success and retry cases | `core/llm.py` | N/A | done |
| `tests/test_schemas.py` | Validate provenance, use-case invariants, evaluation state, impacts, rewrites, and decisions | focused Pydantic and pipeline-state validation tests | `core/schemas.py` | N/A | done |
| `tests/test_domains.py` | Test YAML loading, discovery, dynamic domains, and path validation | `DomainLoader` tests | `core/domains.py`, domain YAML | N/A | done |
| `tests/test_ingest.py` | Test parsing and ingestion | planned ingest tests | `core/ingest.py` | N/A | planned |
| `tests/test_orchestrator.py` | Test workflow orchestration | planned orchestrator tests | `core/orchestrator.py` | N/A | planned |
| `tests/test_approval.py` | Test human approval gating | planned approval tests | `core/approval.py` | N/A | planned |
| `tests/test_audit.py` | Test audit and provenance records | planned audit tests | `core/audit.py` | N/A | planned |
| `tests/test_monitoring.py` | Test monitoring agent behavior | planned monitoring tests | `agents/monitoring.py` | N/A | planned |
| `tests/test_extraction.py` | Test extraction agent behavior | planned extraction tests | `agents/extraction.py` | N/A | planned |
| `tests/test_policy_mapping.py` | Test policy gap mapping | planned policy mapping tests | `agents/policy_mapping.py` | N/A | planned |
| `tests/test_remediation.py` | Test remediation proposals | planned remediation tests | `agents/remediation.py` | N/A | planned |
| `tests/test_dependency.py` | Test dependency impact reporting | planned dependency tests | `agents/dependency.py` | N/A | planned |
| `tests/test_index.py` | Test vector index construction | planned index tests | `rag/index.py` | N/A | planned |
| `tests/test_retrieve.py` | Test evidence retrieval | planned retrieval tests | `rag/retrieve.py` | N/A | planned |
| `tests/test_build.py` | Test LangGraph construction | planned graph tests | `graph/build.py` | N/A | planned |
| `tests/test_app.py` | Test Streamlit application entry | planned UI tests | `ui/app.py` | N/A | planned |
| `tests/test_ui_pages.py` | Test Streamlit review pages | planned page tests | `ui/pages/` | N/A | planned |
| `tests/test_main.py` | Test package entry point | planned entry-point tests | `__main__.py` | N/A | planned |
| `tests/test_check_setup.py` | Test environment setup checks | planned setup tests | `scripts/check_setup.py` | N/A | planned |
