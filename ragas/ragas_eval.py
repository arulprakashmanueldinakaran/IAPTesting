from __future__ import annotations

import asyncio
import json
import os
import re
from pathlib import Path
from typing import Any

from pydantic import BaseModel
import openai

HERE = Path(__file__).parent
SCENARIO_DIR = HERE / "scenarios"

FIELDS = ["invoice_id", "po_number", "vendor_name", "invoice_total"]


class InvoiceExperimentRow(BaseModel):
    invoice_id: str
    po_number: str
    vendor_name: str
    invoice_total: str
    exact_matches: float
    matched: int
    total: int
    mismatches: list[str]
    predicted: dict[str, Any]
    expected: dict[str, Any]


# Ensure Pydantic model is fully initialized when using postponed annotations
InvoiceExperimentRow.model_rebuild()


class InvoiceDataset:
    def __init__(self, samples: list[dict[str, Any]]):
        self._samples = samples if isinstance(samples, list) else [samples]
        self._loaded = False

    def load(self) -> None:
        self._loaded = True

    def __len__(self) -> int:
        return len(self._samples)

    def __iter__(self):
        if not self._loaded:
            self.load()
        for sample in self._samples:
            yield sample


class InvoiceProject:
    def get_dataset(self, dataset_name: str, model: type | None = None):
        if dataset_name != "sample_invoice":
            raise ValueError(f"Unknown dataset: {dataset_name}")

        if not SCENARIO_DIR.exists():
            raise FileNotFoundError(f"Scenario directory not found: {SCENARIO_DIR}")

        scenario_files = sorted(SCENARIO_DIR.glob("*.json"))
        if not scenario_files:
            raise ValueError(f"No scenario files found in {SCENARIO_DIR}")

        print(f"Evaluating scenario files:")
        for scenario_file in scenario_files:
            print(f"  - {scenario_file.name}")

        samples: list[dict[str, Any]] = []
        for scenario_file in scenario_files:
            data = json.loads(scenario_file.read_text(encoding="utf-8"))
            if isinstance(data, list):
                samples.extend(data)
            else:
                samples.append(data)

        print(f"Loaded {len(samples)} sample(s) from {SCENARIO_DIR}")
        return InvoiceDataset(samples)

    def get_experiment(self, baseline_name: str, model: type | None = None):
        raise FileNotFoundError("Baseline experiments are not available for this module")


project = InvoiceProject()


class InvoiceExperiment:
    async def __call__(self, sample: dict[str, Any]) -> InvoiceExperimentRow:
        raw_text = sample["input"].get("raw_text", "")
        predicted = await self.extract_invoice(raw_text)
        expected = sample.get("expected", {})
        result = self.compare(expected, predicted)

        return InvoiceExperimentRow(
            invoice_id=predicted.get("invoice_id", ""),
            po_number=predicted.get("po_number", ""),
            vendor_name=predicted.get("vendor_name", ""),
            invoice_total=predicted.get("invoice_total", ""),
            exact_matches=result["exact_matches"],
            matched=result["matched"],
            total=result["total"],
            mismatches=result["mismatches"],
            predicted=predicted,
            expected=expected,
        )

    async def run_async(self, dataset: Any, name: str | None = None):
        # Run the experiment on the dataset and return a Ragas Experiment object
        rows: list[InvoiceExperimentRow] = []
        for sample in dataset:
            rows.append(await self(sample))

        # Build an Experiment datatable for Ragas to consume
        from ragas.backends.inmemory import InMemoryBackend
        from ragas.experiment import Experiment

        backend = InMemoryBackend()
        exp_name = name or "invoice-experiment"
        experiment_view = Experiment(name=exp_name, backend=backend, data_model=InvoiceExperimentRow, data=rows)
        experiment_view.save()
        return experiment_view

    async def extract_invoice(self, raw_text: str) -> dict[str, str]:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is required for extraction")

        # Use the new OpenAI Python client (v1+) ChatCompletions API
        from openai import OpenAI

        prompt = (
            "Extract the invoice fields from the following invoice text and return only a valid JSON object"
            " with keys invoice_id, po_number, vendor_name, invoice_total. Do not add any explanation.\n\n"
            "IMPORTANT:\n"
            "- invoice_id: extract as-is (e.g., 'INV-001')\n"
            "- po_number: extract as-is (e.g., 'PO-101')\n"
            "- vendor_name: extract as-is (e.g., 'Acme Corp')\n"
            "- invoice_total: extract ONLY the numeric value, no currency symbols or units (e.g., '5000.00', not '$5000.00')\n\n"
            f"Invoice text:\n{raw_text}\n"
        )

        if not api_key:
            print("OPENAI_API_KEY not found, falling back to local extraction.")
            return self.local_fallback_extract(raw_text)

        client = OpenAI(api_key=api_key)

        # call the client in a thread to avoid blocking the event loop
        try:
            resp = await asyncio.to_thread(
                client.chat.completions.create,
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a JSON extractor that returns only the requested fields."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.0,
                max_tokens=300,
            )

            # Extract text from response
            text = resp.choices[0].message.content
            return self.parse_json(text)
        except Exception as exc:
            print(f"OpenAI extraction failed: {exc}. Falling back to local parser.")
            return self.local_fallback_extract(raw_text)

    def parse_json(self, text: str) -> dict[str, str]:
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", text, re.S)
            if not match:
                raise ValueError(f"Unable to parse JSON from model output: {text}")
            parsed = json.loads(match.group(0))

        return {k: str(parsed.get(k, "")).strip() for k in FIELDS}

    def local_fallback_extract(self, raw_text: str) -> dict[str, str]:
        invoice_id = ""
        po_number = ""
        vendor_name = ""
        invoice_total = ""

        id_match = re.search(r"Invoice ID:\s*(\S+)", raw_text, re.IGNORECASE)
        if id_match:
            invoice_id = id_match.group(1).strip()

        po_match = re.search(r"PO Number:\s*(\S+)", raw_text, re.IGNORECASE)
        if po_match:
            po_number = po_match.group(1).strip()

        vendor_match = re.search(r"Vendor:\s*(.+?)(?:\n|$)", raw_text, re.IGNORECASE)
        if vendor_match:
            vendor_name = vendor_match.group(1).strip()

        total_match = re.search(r"Total:\s*\$?(\d+(?:\.\d+)?)", raw_text, re.IGNORECASE)
        if total_match:
            invoice_total = total_match.group(1).strip()

        return {
            "invoice_id": invoice_id,
            "po_number": po_number,
            "vendor_name": vendor_name,
            "invoice_total": invoice_total,
        }

    def compare(self, expected: dict[str, Any], predicted: dict[str, Any]) -> dict[str, Any]:
        total = len(FIELDS)
        matched = 0
        mismatches: list[str] = []

        for key in FIELDS:
            expected_value = str(expected.get(key, "")).strip()
            predicted_value = str(predicted.get(key, "")).strip()
            if expected_value == predicted_value and expected_value != "":
                matched += 1
            else:
                mismatches.append(key)

        return {
            "exact_matches": matched / total if total else 1.0,
            "matched": matched,
            "total": total,
            "mismatches": mismatches,
        }


experiment = InvoiceExperiment()
