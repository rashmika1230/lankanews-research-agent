# LankaNews Research Agent

A local command-line research assistant for topics related to Sri Lanka’s economy and technology. The project is being built step by step, starting with tea exports.

## Current status

The starter accepts a research question and optional period, creates a small plan, searches approved domains when its optional search dependency is installed, and reads bounded HTML/PDF source content. Report drafting is not automated yet.

## Run from the project folder

```powershell
$env:PYTHONPATH = "src"
python -m lankanews_agent.cli --question "How have Sri Lanka's tea exports changed?" --period 2020-2025
```

## Project notes

- [Project plan](PROJECT_PLAN.md)
- [Theory guide](THEORY_GUIDE.md)
- [Architecture](ARCHITECTURE.md)
The starter also includes an approved-domain page reader. It currently supports the Sri Lanka Tea Board, Central Bank of Sri Lanka, and Sri Lanka Customs sites.

Read a page with the current CLI:

```powershell
$env:PYTHONPATH = "src"
python -m lankanews_agent.cli --read-url "https://srilankateaboard.lk/"
```

Only these official domains are accepted by the starter reader: `srilankateaboard.lk`, `cbsl.gov.lk`, and `customs.gov.lk` (including their subdomains). HTML works with the standard library; PDF extraction needs the optional `pdf` extra below.

## Search for official source candidates

The search command needs the optional `ddgs` package. Install the project in editable mode with its search extra:

```powershell
python -m pip install -e ".[search]"
```

Then search for leads:

```powershell
$env:PYTHONPATH = "src"
python -m lankanews_agent.cli --search "Sri Lanka tea export volume and value latest annual report"
```

The command saves results under `outputs/` and filters to approved domains. Search titles and snippets are only discovery hints. Use `--read-url` on a candidate to inspect the original page before creating evidence.

## Review a draft

Create `draft.md` in a run folder and cite evidence IDs in the text like `[E1]`. Then run:

```powershell
$env:PYTHONPATH = "src"
python -m lankanews_agent.cli --review-run "outputs/YOUR_RUN_FOLDER"
```

The default checks require 700–900 words, at least one known evidence citation, no unknown evidence IDs, and a citation in each paragraph that contains a numeral. `review.json` records the results, and `source_references.md` builds a source list for the citations used. These automatic checks cannot judge whether a source truly supports the meaning of a sentence.

## Add a second source to the same run

A report should combine evidence in one ledger. To add another approved HTML page, use both options below. The new source gets the next source ID (`S2`, `S3`, etc.) and its text is saved separately, such as `page_text_S2.txt`:

```powershell
$env:PYTHONPATH = "src"
python -m lankanews_agent.cli --read-url "https://srilankateaboard.lk/tea-statistics-quick-access/" --add-source-to "outputs/YOUR_RUN_FOLDER"
```

Use that source ID when adding an evidence item, for example `--source-id S2`. This page is an official Tea Board statistics directory; inspect its saved text and linked data before deciding whether it supports a claim.

For official PDF reports, install the extra with `python -m pip install -e ".[pdf]"`. The reader extracts at most 30 pages (or a selected `#page=N`) and saves the page numbers read in the run record. Verify table values against the original PDF page before using them.
