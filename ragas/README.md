Ragas evaluation harness for Automated Invoice Processing

This folder contains a minimal Ragas scaffold to evaluate the extraction and matching pipelines.

Quick steps:

1. Activate the test venv:

```powershell
.venv\Scripts\Activate.ps1
```

2. Install Ragas (if not installed):

```powershell
python -m pip install ragas
```

3. Run the experiment (example):

```powershell
python -m ragas run ragas/config.yml --output ragas/reports
```

Notes:
- The `scenarios` directory contains sample inputs and expected outputs.
- The `evaluators` directory contains Python evaluators that compute simple metrics.
- You may need to adapt `config.yml` to your OpenAI key or local model configuration.
