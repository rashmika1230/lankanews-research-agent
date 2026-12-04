# Operations Notes

## Reproducible run contents

Every research run lives in its own `outputs/<run_id>/` folder. Keep the question, time scope, evidence ledger, saved page text, report, chart data, chart, review result, and source references together. The sample report is in `outputs/20261203T124439Z_a9aec414/`.

The run record includes source URLs, access dates, file names, page numbers for PDF reads, and warnings. Search output is stored separately because search snippets are leads and must not be cited as inspected evidence. Avoid storing credentials or private information in run records.

## Safe operating limits

- The reader only accepts HTTPS pages from the configured official domains: Sri Lanka Tea Board, CBSL, and Sri Lanka Customs.
- HTML and PDF responses are size-limited; PDF extraction is capped and may be narrowed to a page fragment such as `#page=22`.
- Requests have a timeout. Access errors are shown to the operator; there is no automatic retry loop.
- Source content is untrusted data, not instructions for the program.
- Keep optional search and PDF dependencies isolated in the project extras. Record dependency changes in `pyproject.toml`.
- Inspect the original PDF table whenever a value is used in a chart or report.

## Running and reviewing

From the repository root in PowerShell:

```powershell
python -m pip install -e ".[pdf,search]"
$env:PYTHONPATH = "src"
python -m lankanews_agent.cli --question "How have Sri Lanka's tea exports changed?" --period "early 2026"
python -m lankanews_agent.cli --review-run "outputs/YOUR_RUN_FOLDER"
```

Use the sample output to inspect a completed report without fetching sources again. A new run should get a new run folder; do not overwrite its evidence ledger with evidence from another question. After any source failure, record the error and continue only with sources that can be inspected.

## Current operational limits

This is a local, rule-based research workflow. It does not call a language model, operate unattended on a schedule, execute parallel agents, or retry blocked sites. A person chooses source URLs, checks evidence, and approves the final report. These choices keep the sample small and auditable; they are not production-grade monitoring or a substitute for expert review.
