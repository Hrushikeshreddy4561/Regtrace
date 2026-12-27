# RegTrace

RegTrace is a human-gated, multi-agent RAG system for tracing RBI circular
changes from policy gaps to downstream impact.

Application code is not implemented yet. This repository currently contains
the project structure and setup configuration.

## Prerequisites

- Windows 10 or 11
- Python 3.11
- [Ollama](https://ollama.com/download/windows)
- Approximately 4 GB free memory for the recommended local model
- Optional: approximately 2 GB free disk space for the model and dependencies

The detected system has 16 GB RAM and Intel Iris Xe integrated graphics with
no dedicated GPU VRAM. The default model is therefore a CPU-friendly 3B model:
`llama3.2:3b`.

## Windows Setup

1. Clone the repository and open PowerShell in the repository root.

2. Create a Python 3.11 virtual environment:

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

   If PowerShell blocks script activation, allow activation for the current
   session:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```

3. Install and start Ollama. If Ollama was not installed through its Windows
   installer, install it, then verify its service:

   ```powershell
   ollama --version
   ollama serve
   ```

   Leave `ollama serve` running in that terminal.

4. In another PowerShell terminal, pull the recommended model:

   ```powershell
   ollama pull llama3.2:3b
   ```

5. Create the local environment file:

   ```powershell
   Copy-Item .env.example .env
   ```

   Keep `OLLAMA_MODEL=llama3.2:3b` for this environment. The application must
   read the model name from `.env` and must not hard-code a model name.

6. Verify Ollama:

   ```powershell
   ollama run llama3.2:3b
   ```

   Enter a short test prompt, then exit with `/bye`.

7. Run tests once application code and tests are present:

   ```powershell
   pytest
   ```

## Model Guidance

The 3B model is a conservative default for 16 GB RAM with no dedicated GPU.
Do not assume larger models will run reliably on this system.

- `llama3.2:3b`: recommended default for CPU-oriented operation
- `phi3:mini`: alternative if the Ollama-pulled model is compatible with the
  system and locally available
- Larger models: only use after checking RAM, VRAM, and Ollama performance

Set the selected model in `.env` as `OLLAMA_MODEL=<model-name>`. Pull it with
`ollama pull <model-name>` before running RegTrace.

## Project Layout

- `src/regtrace/agents/`: multi-agent roles and orchestration nodes
- `src/regtrace/core/`: shared contracts and infrastructure-neutral utilities
- `src/regtrace/graph/`: LangGraph workflow definitions
- `src/regtrace/rag/`: retrieval, embeddings, and vector-store code
- `src/regtrace/ui/`: Streamlit interface
- `domains/kyc/`: KYC circulars, policies, and ground truth
- `domains/payment_auth/`: payment authorization circulars, policies, and
  ground truth
- `tests/`: unit and integration tests
- `eval/`: evaluation datasets and results
- `docs/`: project documentation
- `scripts/`: local automation and maintenance scripts

## Adding a Domain

Create a lowercase-underscore directory under `domains/` and add a
`config.yaml` with the same structure as the existing domain configs:

```yaml
name: example_domain
display_name: Example Domain
description: Description of the domain.
paths:
  manifest: manifest.csv
  graph: graph.yaml
  policy: policies/policy.md
  ground_truth: ground_truth/candidates.csv
```

The paths must be relative to that domain directory and cannot escape it.
The loader discovers domains from their configuration, so adding a conforming
domain does not require application code changes.
