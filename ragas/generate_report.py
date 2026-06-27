from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
import re

from ragas_eval import FIELDS

HERE = Path(__file__).parent
OUT_DIR = HERE / "reports"
OUT_DIR.mkdir(parents=True, exist_ok=True)
SRC = HERE / "run_outputs" / "stdout.txt"


def parse_summary(text: str) -> dict[str, object]:
    # extract experiment and dataset
    exp_match = re.search(r"Experiment:\s*(.+)", text)
    dataset_match = re.search(r"Dataset:\s*(.+?)\s*\(|Dataset:\s*(.+)", text)
    exp = exp_match.group(1).strip() if exp_match else "unknown"
    dataset = None
    if dataset_match:
        dataset = dataset_match.group(1) or dataset_match.group(2)
        if dataset:
            dataset = dataset.strip()
    if not dataset:
        dataset = "unknown"

    scenario_files = []
    scenario_block = re.search(r"Evaluating scenario files:\s*(.*?)\n(?:Loaded|$)", text, re.S)
    if scenario_block:
        scenario_files = [line.strip()[2:] for line in scenario_block.group(1).splitlines() if line.strip().startswith("- ")]

    sample_count = None
    sample_match = re.search(r"Loaded\s+(\d+)\s+sample\(s\)\s+from", text)
    if sample_match:
        sample_count = int(sample_match.group(1))

    rows_loaded = None
    rows_match = re.search(r"(?:[^\w]*)?Loaded dataset with\s+(\d+)\s+rows", text)
    if rows_match:
        rows_loaded = int(rows_match.group(1))
    if rows_loaded is None and sample_count is not None:
        rows_loaded = sample_count

    status = "failed" if re.search(r"Error running evaluation:", text) else "success"
    error_message = None
    if status == "failed":
        err_match = re.search(r"Error running experiments:(.*?)\nError running evaluation:", text, re.S)
        if err_match:
            error_message = err_match.group(1).strip()

    # extract numerical metrics table rows like: │ exact matches │   0.750 │
    metrics = {}
    for m in re.finditer(r"│\s*([^│]+?)\s*│\s*([0-9]+(?:\.[0-9]+)?)\s*│", text):
        key = m.group(1).strip().lower().replace(" ", "_")
        val = float(m.group(2))
        metrics[key] = val

    return {
        "experiment": exp,
        "dataset": dataset,
        "scenario_files": scenario_files,
        "sample_count": sample_count,
        "rows_loaded": rows_loaded,
        "status": status,
        "error_message": error_message,
        "metrics": metrics,
        "field_count_per_row": len(FIELDS),
    }


text = ""
if SRC.exists():
    text = SRC.read_text(encoding="utf-8", errors="replace")
else:
    raise SystemExit(f"Missing run output: {SRC}")

summary = parse_summary(text)

now = datetime.now(timezone.utc)
report = {
    "experiment": summary["experiment"],
    "dataset": summary["dataset"],
    "scenario_files": summary["scenario_files"],
    "sample_count": summary["sample_count"],
    "rows_loaded": summary["rows_loaded"],
    "field_count_per_row": summary["field_count_per_row"],
    "status": summary["status"],
    "error_message": summary["error_message"],
    "metrics": summary["metrics"],
    "generated_at": now.isoformat().replace("+00:00", "Z"),
    "raw_output": text,
}

ts = now.strftime("%Y%m%dT%H%M%SZ")
json_path = OUT_DIR / f"report-{ts}.json"
html_path = OUT_DIR / f"report-{ts}.html"

json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

html = f"""
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Ragas Evaluation Report - {exp}</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 24px; }}
    table {{ border-collapse: collapse; margin-top: 12px; }}
    td, th {{ border: 1px solid #ddd; padding: 8px; }}
    pre {{ background:#f6f6f6; padding:12px; overflow:auto }}
  </style>
</head>
<body>
  <h1>Ragas Evaluation Report</h1>
  <p><strong>Experiment:</strong> {exp}</p>
  <p><strong>Dataset:</strong> {dataset}</p>
  <p><strong>Scenario files:</strong> {', '.join(scenario_files) if scenario_files else 'none'}</p>
  <p><strong>Loaded samples:</strong> {sample_count if sample_count is not None else 'unknown'}</p>
  <p><strong>Dataset rows:</strong> {rows_loaded if rows_loaded is not None else 'unknown'}</p>
  <p><strong>Fields checked per row:</strong> {field_count_per_row}</p>
  <p><strong>Status:</strong> {status}</p>
  {f"<p><strong>Error:</strong> {error_message}</p>\n" if error_message else ''}
  <p><em>Note: the metric named <strong>total</strong> counts the number of fields checked per invoice row (for example, 4 fields), not the number of rows evaluated.</em></p>
  <h2>Metrics</h2>
  <table>
    <thead><tr><th>Metric</th><th>Value</th></tr></thead>
    <tbody>
"""
for k, v in metrics.items():
    html += f"    <tr><td>{k}</td><td>{v}</td></tr>\n"
html += """
    </tbody>
  </table>
  <h2>Raw Output</h2>
  <pre>{}</pre>
</body>
</html>
""".format(text.replace('<', '&lt;').replace('>', '&gt;'))

html_path.write_text(html, encoding="utf-8")

print("Wrote:", json_path)
print("Wrote:", html_path)
