# Science Discovery Platform

A modular Python/Streamlit platform for AI-assisted scientific evidence synthesis and falsifiable hypothesis generation across four input types: literature, experimental datasets, simulation outputs, and visual data. It also accepts desired and undesired reasoning-method prompts.

## What this first version does

- Ingests PDFs, TXT, Markdown, BibTeX, CSV, Excel, JSON, simulation logs, and images.
- Preserves file metadata, source provenance, upload timestamps, notes, data type, and processing status.
- Extracts text from PDFs with PyMuPDF, summarizes tables with pandas, and loads images with PIL.
- Runs a complete ten-layer scientific discovery workflow.
- Saves every layer as Markdown and JSON.
- Saves tabular outputs as CSV where appropriate.
- Uses stable artifact fields: `artifact_id`, `layer_number`, `layer_name`, `creation_timestamp`, `input_sources`, `output_type`, `summary`, `structured_results`, `uncertainties`, `assumptions`, `limitations`, `provenance`, and `next_layer_inputs`.
- Includes a placeholder `call_llm(prompt: str) -> str` that is easy to replace with OpenAI, Anthropic, Gemini, local models, or another provider.

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the Streamlit app

```bash
streamlit run app.py
```

Upload files in the six input modules, set desired and undesired prompt methods, then click **Run full ten-layer pipeline**.

## Run the sample workflow

```bash
python examples/sample_workflow.py
```

Outputs are written under:

- `data/outputs/markdown/`
- `data/outputs/json/`
- `data/outputs/csv/`
- `data/outputs/reports/`

## Replacing the LLM placeholder

Edit `src/llm_client.py`:

```python
def call_llm(prompt: str, provider: str | None = None, model: str | None = None) -> str:
    # Call your provider here.
    # Do not hard-code API keys. Load from environment variables or a secret manager.
    return response_text
```

The prompt is assembled from system instructions, workflow stage, source content, previous artifacts, desired methods, undesired methods, requested Markdown format, and JSON schema.

## Safety and scientific interpretation

The platform never treats generated hypotheses as true. Outputs should distinguish observed evidence, extracted claims, model outputs, inferred mechanisms, speculative hypotheses, and recommended validation steps.

## Project structure

```text
science_discovery_platform/
app.py
requirements.txt
README.md
config.py
data/
  literature/ datasets/ simulations/ visuals/ outputs/
prompts/
schemas/
src/
examples/
```
