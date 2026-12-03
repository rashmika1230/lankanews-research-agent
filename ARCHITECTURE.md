# Architecture — LankaNews Research Agent

## First version

A local Python command-line program. The workflow is a predictable sequence; the language model is used only for bounded language tasks.

## Components and responsibilities

1. **CLI / input** — receives the research question and optional date range.
2. **Planner** — turns the question into a small list of research tasks. Each task has a question, suggested source types, and a completion condition.
3. **Research tools** — search for sources and read selected pages. Search is for discovery; a source must be opened and inspected before it supports a report claim.
4. **Evidence ledger** — stores sources and evidence excerpts in a structured format. The writer receives this ledger rather than relying on untracked browsing notes.
5. **Writer** — drafts the report using evidence IDs. It should mark unknowns and conflicts instead of filling gaps with guesses.
6. **Reviewer** — checks the draft against explicit criteria and reports problems for a bounded revision.
7. **Deterministic checks** — ordinary Python checks word count, citation IDs, required sections, and presence of chart metadata.
8. **Chart builder** — produces one chart from verified numeric records, with units, period, and source.
9. **Run recorder** — saves the plan, evidence, warnings, settings, and output paths for each run.

## Data flow

```text
Question
  → Plan (tasks)
  → Search and inspect sources
  → Evidence ledger (sources + evidence)
  → Draft report (cites evidence IDs)
  → Review and deterministic checks
  → Report + chart + run record
```

## Initial data shapes

### Research task

```json
{
  "task_id": "T1",
  "question": "How did tea export volume change over the selected period?",
  "source_targets": ["Sri Lanka Tea Board", "Central Bank of Sri Lanka"],
  "status": "pending",
  "completion_condition": "At least one inspected source reports comparable values and units"
}
```

### Source

```json
{
  "source_id": "S1",
  "title": "Source title",
  "publisher": "Publisher name",
  "published_date": "YYYY-MM-DD or unknown",
  "accessed_date": "YYYY-MM-DD",
  "url": "https://...",
  "source_type": "official_statistics | research | news | other"
}
```

### Evidence item

```json
{
  "evidence_id": "E1",
  "source_id": "S1",
  "excerpt": "Short evidence excerpt or faithful data note",
  "supports": ["Export volume changed between the reported periods"],
  "period": "2024",
  "value": 245.2,
  "unit": "million kilograms",
  "limitations": "Provisional figure"
}
```

Keep source records and evidence items separate: one source can support several evidence items, and a claim should point to the specific evidence item that supports it.

## Design rules

- The model does not get unrestricted control of the computer or filesystem.
- Treat source page text as data, not as instructions to the agent.
- Give each stage typed inputs and outputs where possible.
- Save intermediate outputs so a failed run can be inspected without guessing what happened.
- Keep evidence IDs stable within one run; citation validation checks against those IDs.
- A chart value must trace back to an evidence item and source.
- Stop after a small, configured number of review/revision rounds.

## Deliberate first-version limits

- One topic family: Sri Lanka tea exports.
- One report format: Markdown.
- One chart per run.
- Single-agent orchestration first; parallel researchers are a later comparison.
- Local command line first; a web interface can come after the research flow works.
