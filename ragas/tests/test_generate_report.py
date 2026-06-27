from pathlib import Path

import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))

from generate_report import parse_summary


def test_parse_summary_reads_loaded_rows_and_field_count():
    text = """Running evaluation: ragas/ragas_eval.py
Dataset: sample_invoice
Evaluating scenario files:
  - sample_invoice.json
  - sample_invoice_002.json
Loaded 6 sample(s) from C:/tmp/scenarios
✓ Loaded dataset with 6 rows
"""

    summary = parse_summary(text)

    assert summary["sample_count"] == 6
    assert summary["rows_loaded"] == 6
    assert summary["field_count_per_row"] == 4
