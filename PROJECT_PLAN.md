# LankaNews Research Agent — Project Plan

## Project goal

Build a portfolio-ready research agent that accepts a question about Sri Lanka’s economy or technology, gathers evidence from reliable sources, checks its own draft, and produces an approximately 800-word report with linked citations and one chart.

Example question: **How are Sri Lanka’s tea exports performing in 2026?**

The project should demonstrate task decomposition, tool use, planning, reflection, optional multi-agent research, evaluation, error analysis, and basic operations (run logs, configuration, and reproducible runs).

## Delivered sample and implementation status

The first portfolio sample is complete in `outputs/20261203T124439Z_a9aec414/`: it contains the saved research plan, evidence ledger, inspected Tea Board and CBSL source text, an 864-word cited report, chart and chart data, source references, and a passing deterministic review. The report separates the older Tea Board quarterly values from the newer CBSL two-month series and labels CBSL figures provisional.

Implemented now: rule-based decomposition, approved-domain search and page reading, PDF page extraction, structured evidence records, an inspectable run folder, a deterministic reflection/reviewer pass, a sourced static chart, small evaluation cases, error analysis, and operating guidance. The evaluation set is defined but has not been run as a benchmark. Parallel agent execution and a writer model are design extensions, not implemented capabilities. The sample uses one sequential research process and human source verification.

## What the first version will do

1. Accept a research question and a reporting date or time range.
2. Create a short research plan with subquestions and source targets.
3. Search approved source types, such as Sri Lankan government departments, the Central Bank, international organizations, and established research publications.
4. Open and extract relevant evidence, recording the page title, publisher, date, URL, and supporting excerpt for each claim.
5. Draft a report of about 800 words, with citations placed next to supported claims.
6. Check whether important claims have evidence, sources are credible and recent enough, and the report meets the requested length.
7. Create one chart from cited, structured data, with units, date range, and source shown.
8. Save the report, chart, source list, and run metadata as project outputs.

The agent should say when evidence is missing or conflicting. It must not invent statistics, dates, sources, or quotations. Search results alone are leads; important claims should be checked against the underlying source.

## Suggested workflow and system design

`Question → Planner → Research tasks → Source tools → Evidence ledger → Writer → Reviewer → Chart builder → Saved report`

- **Planner:** turns the question into subquestions, a date range, and source targets.
- **Researcher:** searches and reads sources; can work sequentially in the first version.
- **Evidence ledger:** stores source metadata and claim-level evidence separately from prose.
- **Writer:** drafts the report using only the evidence ledger.
- **Reviewer (reflection):** checks citations, factual support, balance, recency, word count, and chart consistency. It returns specific fixes; it does not silently make unsupported claims.
- **Chart builder:** uses verified numeric data and labels the axes, units, time period, and source.
- **Run record:** captures the question, plan, sources, warnings, model/tool settings, timings, and output locations.

Keep each stage small and inspectable. A regular workflow is the baseline; add parallel or multi-agent work only after it is reliable.

## Project stages

### Stage 1 — Define scope and quality rules

- Choose the initial topic area (for example, trade, tourism, inflation, energy, or technology).
- Select one sample question and define what “about 800 words” means (suggested range: 700–900 words, excluding references).
- Write source-selection rules and citation format.
- Decide the output format and folder structure.

**Deliverable:** project requirements, source policy, and one example question.

### Stage 2 — Build a small end-to-end baseline

- Implement question intake, a fixed research plan, source search/opening, evidence capture, report writing, and output saving.
- Start with a manageable set of approved sources and a small number of searches.
- Produce a report and a chart from the same verified dataset.
- Keep the research steps visible in the saved run record.

**Deliverable:** one reproducible run that produces a cited report, source list, chart, and run metadata.

### Stage 3 — Add task decomposition and planning

- Break the topic into focused questions (such as trend, drivers, comparison, and outlook).
- Assign each task suitable source types and a completion condition.
- Track task status and identify evidence gaps before writing.
- Avoid expanding the scope beyond what the evidence can answer.

**Deliverable:** a plan and task list saved with each run.

### Stage 4 — Strengthen tool use and evidence handling

- Add or refine tools for search, page reading, data extraction, and chart creation.
- Normalize source metadata and store short evidence excerpts with URLs.
- Deduplicate sources and flag inaccessible, stale, or conflicting material.
- Make tool failures visible and retry only when appropriate.

**Deliverable:** an auditable evidence ledger and useful recovery behavior.

### Stage 5 — Add reflection and report checks

- Review every factual paragraph against the evidence ledger.
- Check that citations resolve to the right source and substantiate nearby claims.
- Check dates, units, arithmetic, word count, chart labels, and whether uncertainty is described fairly.
- Ask for targeted revision when checks fail; do not loop indefinitely.

**Deliverable:** a review checklist, revision limit, and final quality summary.

### Stage 6 — Compare single-agent and multi-agent planning

- First establish a reliable single-agent baseline.
- Then try parallel research tasks (for example, one agent for official statistics and one for context/reports), with shared source and citation rules.
- Have one coordinator merge evidence, remove duplicates, resolve disagreements, and run the same review checks.
- Compare quality, time, tool use, and cost/complexity. Keep multi-agent mode only if it improves results.

**Deliverable:** a documented comparison and a clear reason for the chosen default.

### Stage 7 — Build evaluations and error analysis

Create a small test set of representative questions, including at least one with sparse or conflicting evidence. Score runs on:

- factual support and citation correctness;
- source reliability and freshness;
- coverage of the planned subquestions;
- numerical and chart accuracy;
- word-count compliance and readability;
- honest handling of uncertainty and tool errors.

For each failure, record the symptom, likely cause, evidence, and a specific fix. Re-run the same cases after changes to check for regressions. Use human review for a sample of reports; automated checks alone cannot establish that a source truly supports a claim.

**Deliverable:** evaluation cases, scoring guide, results, and a short error-analysis report.

### Stage 8 — Add basic operations and portfolio polish

- Keep secrets out of source files; use environment configuration where needed.
- Add structured logs, run IDs, timeouts, bounded retries, and clear error messages.
- Record model/tool versions and output timestamps so runs can be repeated and compared.
- Document setup, usage, limitations, source policy, architecture, evaluation results, and a sample run.
- Include a sample report and chart, plus a short demo or screenshots if useful.

**Deliverable:** readable repository, setup guide, sample outputs, and a concise portfolio case study.

## Proposed repository layout

```text
lankanews-research-agent/
├── README.md
├── PROJECT_PLAN.md
├── src/
│   ├── planner/
│   ├── tools/
│   ├── research/
│   ├── writing/
│   ├── evaluation/
│   └── charts/
├── data/
│   └── eval_cases/
├── outputs/
│   └── sample_run/
├── docs/
│   ├── architecture.md
│   └── error_analysis.md
└── .env.example
```

Adjust this to the language and framework you choose; the folders are a guide, not a requirement.

## Definition of done for a portfolio release

- A new user can follow the README to run the sample question.
- The output contains an approximately 800-word report, linked citations, a source list, and one chart based on cited data.
- The run record shows the plan, evidence sources, warnings, and final checks.
- Evaluation cases and results are included, with at least a few real failure examples and fixes.
- The project explains its limits, especially that generated research needs human review before important decisions.

## Recommended first milestone

Start with one topic and one complete, inspectable sample run. A strong first candidate is **Sri Lanka tea exports**, using the latest available official data and clearly stating its reporting period. Once that path works end-to-end, generalize the planner and compare single-agent with multi-agent research.

## Decisions to make next

1. Which initial topic should the sample run cover?
2. Which language/framework do you want to use?
3. Should the first version run locally from the command line, or as a small web app?
