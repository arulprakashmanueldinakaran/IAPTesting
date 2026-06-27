#!/usr/bin/env python
"""Generate Ragas scenario files from actual invoice PDFs."""
import sys
sys.path.insert(0, r'C:\Users\admin\InvoiceGeneration\automated-invoice-processing\invoice-ai-backend')

from invoice_agent.ingestion.loader import load_document
from pathlib import Path
import json
import re

invoices_dir = Path(r'C:\Users\admin\InvoiceGeneration\py_grp_5_Invoice_Processing_Agent\data\invoices')
scenarios_dir = Path(__file__).parent / 'scenarios'
scenarios_dir.mkdir(parents=True, exist_ok=True)

def extract_fields(text: str) -> dict:
    """Extract invoice fields from raw text."""
    fields = {
        "invoice_id": "",
        "po_number": "",
        "vendor_name": "",
        "invoice_total": ""
    }
    
    # Invoice ID
    match = re.search(r'Invoice ID:\s*(\S+)', text, re.IGNORECASE)
    if match:
        fields["invoice_id"] = match.group(1)
    
    # PO Number
    match = re.search(r'PO Number:\s*(\S+)', text, re.IGNORECASE)
    if match:
        fields["po_number"] = match.group(1)
    
    # Vendor
    match = re.search(r'Vendor:\s*(.+?)(?:\n|$)', text, re.IGNORECASE)
    if match:
        fields["vendor_name"] = match.group(1).strip()
    
    # Total
    match = re.search(r'Total:\s*(\d+(?:\.\d+)?)', text, re.IGNORECASE)
    if match:
        fields["invoice_total"] = match.group(1)
    
    return fields

# Generate scenarios from PDFs
pdf_files = sorted(invoices_dir.glob('INV-*.pdf'))[:5]

for idx, pdf_path in enumerate(pdf_files, 1):
    try:
        text = load_document(str(pdf_path), 'pdf')
        expected = extract_fields(text)
        
        scenario = {
            "id": f"sample-invoice-{idx:03d}",
            "input": {
                "file_path": str(pdf_path.relative_to(invoices_dir.parent.parent)),
                "file_format": "pdf",
                "raw_text": text,
                "metadata": {"source": pdf_path.name}
            },
            "expected": {
                **expected,
                "line_items": []
            }
        }
        
        scenario_file = scenarios_dir / f"sample_invoice_{idx:03d}.json"
        scenario_file.write_text(json.dumps(scenario, indent=2), encoding='utf-8')
        print(f"Created {scenario_file.name}")
        print(f"  Fields: {expected}\n")
    except Exception as e:
        print(f"Error processing {pdf_path.name}: {e}")

print(f"\nGenerated {len(list(scenarios_dir.glob('sample_invoice_*.json')))} scenario files")
