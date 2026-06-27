# Run Ragas experiment (PowerShell)
& ..\.venv\Scripts\Activate.ps1

# Load environment variables from .env if present
if (Test-Path "..\.env") {
    Get-Content "..\.env" | ForEach-Object {
        if ($_ -match '^[ \t]*([^#=][^=]*)=(.*)$') {
            $name = $matches[1].Trim()
            $value = $matches[2]
            Set-Item -Path env:$name -Value $value
        }
    }
}

ragas evals ragas_eval.py --dataset sample_invoice --metrics exact_matches,matched,total
