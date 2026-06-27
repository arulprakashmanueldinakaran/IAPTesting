def evaluate(predicted: dict, expected: dict) -> dict:
    """Simple evaluator: compares key fields and returns metrics.

    Returns a dict with keys:
    - `exact_matches`: percentage of exact field matches (0..1)
    - `mismatches`: list of field names that differ
    """
    fields = ["invoice_id", "po_number", "vendor_name", "invoice_total"]
    total = len(fields)
    matches = 0
    mismatches = []

    for f in fields:
        p = predicted.get(f)
        e = expected.get(f)
        if p is None and e is None:
            matches += 1
        elif p is None or e is None:
            mismatches.append(f)
        else:
            if str(p).strip() == str(e).strip():
                matches += 1
            else:
                mismatches.append(f)

    return {
        "exact_matches": matches / total if total else 1.0,
        "mismatches": mismatches,
        "matched": matches,
        "total": total
    }
