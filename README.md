# LankaNews Research Agent

A small, inspectable Python research workflow for questions about Sri Lanka’s economy and technology. The portfolio example studies tea exports using official Sri Lanka Tea Board and Central Bank of Sri Lanka (CBSL) material.

## Sample result

The completed sample run contains an 850-word report, inline evidence citations, source references, a chart, the chart’s CSV data, an evidence ledger, saved source text, and an automatic review result:

- [Research report](outputs/20261203T124439Z_a9aec414/draft.md)
- [Chart](outputs/20261203T124439Z_a9aec414/chart.svg)
- [Chart data](outputs/20261203T124439Z_a9aec414/chart_data.csv)
- [Evidence ledger](outputs/20261203T124439Z_a9aec414/evidence_ledger.json)
- [Review result](outputs/20261203T124439Z_a9aec414/review.json)
- [Source references](outputs/20261203T124439Z_a9aec414/source_references.md)

The report compares CBSL tea export earnings for January–February 2025 and 2026. CBSL marks 2026 data provisional. It separately discusses February volume and price; those measures are not mixed into the earnings chart. The report explains that the captured sample is not a complete annual outlook.

## What the project demonstrates

- **Planning and task decomposition:** a rule-based planner breaks a question into four research tasks.
- **Tool use:** approved-domain search, bounded HTML/PDF reading, evidence capture, and citation review.
- **Evidence discipline:** source records and exact excerpts are stored separately from claims and prose.
- **Reflection:** deterministic checks flag word-count and citation problems; people still check source support.
- **Evaluation and error analysis:** sample evaluation cases and a documented error log are in `data/eval_cases/` and `docs/EVALUATION_AND_ERROR_ANALYSIS.md`.
- **Operations:** each run stores source text, metadata, warnings, evidence, report outputs, and review results in its own folder.
- **Multi-agent planning:** the proposed parallel researcher/coordinator design and a fair comparison method are documented. The current implementation runs sequentially and does not launch multiple model agents.

## Requirements and setup

Python 3.11 or later is required. From PowerShell in the repository root:

```powershell
python -m pip install -e ".[pdf,search]"
$env:PYTHONPATH = "src"
```

The search and PDF features use optional open-source dependencies. To install only the basic project, use `python -m pip install -e .`.

## Try it

Print the research plan:

```powershell
$env:PYTHONPATH = "src"
python -m lankanews_agent.cli --question "How have Sri Lanka's tea exports changed?" --period "early 2026"
```

Search for official source candidates:

```powershell
python -m lankanews_agent.cli --search "Sri Lanka tea export volume and earnings official statistics"
```

Search results are leads only. Inspect a result with `--read-url`, then copy a supporting excerpt into `--add-evidence-to`. For PDFs, use a page fragment such as `#page=22` to capture only the relevant page. The reader accepts HTTPS pages from `srilankateaboard.lk`, `cbsl.gov.lk`, and `customs.gov.lk`.

To review a draft in a run folder:

```powershell
python -m lankanews_agent.cli --review-run "outputs/YOUR_RUN_FOLDER"
```

The default review range is 700–900 words. It verifies known evidence IDs, numeric paragraph citations, and word count, then writes `review.json` and `source_references.md`. It cannot determine whether a source truly supports a claim.

## Project guides

- [Project plan](PROJECT_PLAN.md)
- [Theory guide](THEORY_GUIDE.md)
- [Architecture](ARCHITECTURE.md)
- [Tools and evidence](docs/TOOLS_AND_EVIDENCE.md)
- [Evaluation and error analysis](docs/EVALUATION_AND_ERROR_ANALYSIS.md)
- [Operations](docs/OPERATIONS.md)

## Current limits

This is a local, rule-based prototype, not an autonomous news service. It does not generate prose with an LLM, run unattended, or execute multiple research agents. A person selects and checks the sources, confirms table values, and reviews the final report. The sample’s Tea Board quarterly figures and CBSL two-month figures use different reporting windows and are explicitly kept separate.
