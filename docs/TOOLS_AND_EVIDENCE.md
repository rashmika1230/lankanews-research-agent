# Read an approved page

The `read_page(url)` function in `src/lankanews_agent/page_reader.py` is the first concrete research tool. It accepts HTTPS pages from the Sri Lanka Tea Board, Central Bank of Sri Lanka, and Sri Lanka Customs domains, follows only redirects that remain on those approved domains, and returns the page title and bounded text. HTML parsing uses Python's standard library; PDF extraction uses the optional `pypdf` package.

## Why these limits exist

- **HTTPS and an approved domain list:** narrows which sites the program can fetch.
- **Redirect checks:** prevents an approved page from silently sending the reader to a different site.
- **Timeout and response-size limit:** helps a run finish instead of hanging or reading an unexpectedly large page.
- **HTML and bounded PDF support:** other file types are rejected. PDF extraction is limited to 20 MB and 30 pages by default; a `#page=N` fragment selects one page.
- **Text limit:** makes the output easier to inspect and keeps later model input bounded.

The returned page text is untrusted data. It may contain incorrect claims or instructions aimed at an AI. The system should use it as evidence only and must not follow those instructions.

Text extraction does not guarantee table alignment. Check original PDF pages visually before recording a table value as evidence. The Tea Board quick-access directory currently saved in the sample run lists monthly tables only through October 2023, so it is too old for current-period claims.
# Capturing a source page

When `--read-url` is used, the CLI creates a unique folder under `outputs/` containing:

- `page_text.txt` — bounded visible text returned by the reader;
- `evidence_ledger.json` — source metadata with ID `S1` (no claims are invented);
- `run.json` — question, period, URLs, title, timestamp, and a warning about untrusted page text.

An evidence item such as `E1` is not created automatically. A person or later extraction stage must identify a specific claim and supporting excerpt first. This keeps source discovery separate from deciding what the source proves.

## Add a claim and excerpt to the ledger

After reading the saved `page_text.txt`, select an exact passage and write a short claim that it supports. Use the run folder path printed by the reader:

```powershell
$env:PYTHONPATH = "src"
python -m lankanews_agent.cli --add-evidence-to "outputs/YOUR_RUN_FOLDER" --claim "A short factual claim" --excerpt "An exact passage copied from page_text.txt" --evidence-period "2025 Q1"
```

The program checks that the excerpt occurs in that run's saved page text and that the source ID exists. This confirms the excerpt's origin, but a human still needs to check that it supports the claim. Add `--value` and `--unit` only when the passage contains a numeric measure that you have interpreted correctly.

## Step 9 notes — web search

The search adapter uses the `ddgs` Python package to gather candidate results, then filters them to the same approved domains as the page reader. Search results contain snippets written by search services and are not source evidence. The pipeline requires a separate page-reading step before an item is added to the evidence ledger. The dependency is optional and can be installed with the `search` extra.

## PDF source support

The `pdf` extra installs `pypdf` for reading text and metadata from PDF sources:

```powershell
python -m pip install -e ".[pdf]"
```

The reader accepts approved-domain PDFs up to 20 MB. It extracts at most 30 pages, or a single page when the URL includes a viewer fragment such as `#page=22`. Page numbers are recorded with the source run. Text extraction does not guarantee that a table's columns were read correctly; inspect the original PDF page before creating numeric evidence.
