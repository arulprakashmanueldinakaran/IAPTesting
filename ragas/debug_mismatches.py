"""Extract and display mismatches from the last evaluation run."""
from pathlib import Path
import json

HERE = Path(__file__).parent
SCENARIO_FILE = HERE / "scenarios" / "sample_invoice.json"

# Load the scenario
scenario = json.loads(SCENARIO_FILE.read_text(encoding="utf-8"))
expected = scenario["expected"]
raw_text = scenario["input"]["raw_text"]

print("=== Sample Invoice Evaluation Debug ===\n")
print("RAW INPUT TEXT:")
print(raw_text)
print("\n" + "="*50)
print("\nEXPECTED VALUES:")
for k in ["invoice_id", "po_number", "vendor_name", "invoice_total"]:
    print(f"  {k}: {repr(expected.get(k))}")

# Re-run extraction with the same logic
import sys
import asyncio
sys.path.insert(0, str(HERE))
from ragas_eval import InvoiceExperiment

async def test():
    exp = InvoiceExperiment()
    predicted = await exp.extract_invoice(raw_text)
    result = exp.compare(expected, predicted)
    
    print("\n" + "="*50)
    print("\nPREDICTED VALUES:")
    for k in ["invoice_id", "po_number", "vendor_name", "invoice_total"]:
        print(f"  {k}: {repr(predicted.get(k))}")
    
    print("\n" + "="*50)
    print(f"\nCOMPARISON RESULTS:")
    print(f"  Matched: {result['matched']} / {result['total']}")
    print(f"  Exact Match Ratio: {result['exact_matches']}")
    print(f"  Mismatches: {result['mismatches']}")
    
    if result['mismatches']:
        print("\n" + "="*50)
        print("\nMISMATCHED FIELDS:")
        for field in result['mismatches']:
            exp_val = str(expected.get(field, "")).strip()
            pred_val = str(predicted.get(field, "")).strip()
            print(f"  {field}:")
            print(f"    Expected: {repr(exp_val)}")
            print(f"    Predicted: {repr(pred_val)}")

asyncio.run(test())
