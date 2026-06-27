# IAPTesting

This directory provides a dedicated test harness for the invoice processing projects in the sibling workspace.

## What is included

- `requirements.txt` for test runtime dependencies
- `pytest.ini` for pytest configuration
- `tests/` with starter test files verifying the backend and the `py_grp_5` agent code

## Setup

1. Create and activate a Python virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

2. Install test dependencies:

```powershell
pip install -r requirements.txt
```

3. Add your OpenAI API key to a local `.env` file in the `IAPTesting` folder:

```text
OPENAI_API_KEY=your_openai_api_key_here
```

4. Run tests:

```powershell
pytest
```
## Ragas evaluation

- `ragas` is pinned to `0.4.3` for compatibility with this test harness.
- `langchain-community` is pinned to `0.3.31` to ensure the `langchain_community.chat_models.vertexai` module is available for Ragas.
- If you use OpenAI as the model provider, set `OPENAI_API_KEY` before running the experiment.

### Run the sample Ragas evaluation

```powershell
.
agas\run_experiment.ps1
```

This executes `ragas evals ragas/ragas_eval.py --dataset sample_invoice --metrics exact_matches,matched,total`.
## Notes

- Tests currently perform syntax and structure validation for key Python modules.
- You can extend the `tests/` files with business rule validation, API route tests, mocked AI prompt regression, and end-to-end scenarios.
