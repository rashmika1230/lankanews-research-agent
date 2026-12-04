# Evaluation and Error Analysis

## Evaluation approach

The project uses two kinds of checks:

1. **Automatic checks** run from `report_review.py`: 700–900 report words, at least one known evidence citation, no unknown evidence IDs, and a citation in every paragraph containing a numeral. The reviewer also writes a JSON result and a source-reference list.
2. **Human checks** verify that each cited excerpt supports the sentence, compare extracted PDF values with the original table, confirm that periods and units match, and check whether uncertainty is described honestly. The automatic checks cannot establish factual support.

The sample run passed the automatic checks at 864 words with known citations E1–E5. The primary-source excerpts in the ledger were reviewed against the saved Tea Board page text and the relevant CBSL PDF pages. This is one manually inspected sample, not a statistically meaningful quality benchmark.

## Small evaluation set

`data/eval_cases/cases.json` contains repeatable evaluation prompts. When running them, score each dimension from 0 (failed) to 2 (good): source quality, claim support, period/unit accuracy, coverage of plan, uncertainty/error handling, and chart integrity. A human reviewer should record a short reason for each score. Do not treat a high automatic score as a factual guarantee.

## Error log from the sample run

| Symptom | Cause | Fix | Remaining limitation |
|---|---|---|---|
| CBSL rejected the first PDF request with HTTP 403 | The reader identified itself with a custom client name | Use a browser-compatible User-Agent and PDF Accept header in `page_reader.py`; the user then captured the official PDF successfully | Some sites can still block automated access; do not bypass access controls |
| Extracted full PDF text ended before the export tables | The reader caps text size and page count | Read the needed PDF pages individually with `#page=21` and `#page=22` | PDF table layout must still be checked against the PDF page |
| Tea Board statistics directory did not supply current numeric data in its saved text | The directory points to separate data resources and the captured page text was not the underlying dataset | Keep it as a discovery source only; use inspected data pages/reports for claims | The final sample uses Tea Board Q1 historical figures and CBSL Jan–Feb figures; they are not one continuous series |
| First report draft exceeded the requested word range and the title triggered the numeric-paragraph check | Draft was too long, and the simple reviewer treated a year in the title as an uncited numeric paragraph | Edited to 864 words and removed the year from the title | The reviewer is deliberately simple; future versions should distinguish headings from report paragraphs |

## Multi-agent design and status

The implemented sample run uses one sequential research process. The multi-agent pattern is documented as a proposed evaluation: a statistics researcher gathers official time series, a context researcher finds definitions and caveats, and a coordinator deduplicates evidence and resolves differences before drafting. The project has not run independent agents or measured whether they improve quality. A future comparison should use the same questions, source policy, and rubric for single-agent and parallel runs, then compare factual support, coverage, elapsed time, and tool failures.
