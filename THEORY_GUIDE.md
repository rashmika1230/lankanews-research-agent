# LankaNews Research Agent — Learning Guide

This guide follows the project build. Each topic includes the idea to learn, why it matters here, and what to demonstrate in the portfolio.

## Learning path

### 1. Agents and workflows

**Theory:** An LLM agent is a program that uses a language model to make bounded decisions, often by choosing among tools and deciding what step to take next. A workflow is a sequence of defined steps. Many useful systems combine both: fixed stages for safety and repeatability, with model decisions inside a stage.

**In this project:** Keep the overall path fixed (plan → search → read → collect evidence → write → review → chart). Let the model help interpret the question, suggest subquestions, and summarize evidence. Keep saving files, counting words, validating citation IDs, and drawing charts as ordinary code.

**Portfolio evidence:** architecture diagram, explanation of which decisions use the model and which use regular code.

### 2. Task decomposition and planning

**Theory:** Decomposition breaks a broad request into smaller questions that can be answered and checked independently. A plan should identify tasks, dependencies, expected outputs, and stopping conditions. Planning is useful when it reduces missed questions; unnecessary planning adds delay and complexity.

**In this project:** Turn “How are tea exports doing?” into questions about volume/value trends, destinations, drivers, and limitations. Give each task a suitable source target and require evidence before marking it complete.

**Portfolio evidence:** saved plan and task-status record for each run.

### 3. Tool use

**Theory:** A tool gives the model a defined capability, such as web search or reading a page. Tool schemas define allowed inputs and outputs. Tool results are untrusted data: they can be incomplete, misleading, or contain text that should not be treated as instructions.

**In this project:** Use search to discover sources, page reading to inspect them, and regular code to parse structured data and draw the chart. Limit retries, handle missing pages, and record failures.

**Portfolio evidence:** tool descriptions, example calls/results, and a run log that shows errors clearly.

### 4. Source quality and evidence-grounded writing

**Theory:** Retrieval finds potentially useful material; grounding means claims in the answer are supported by inspected evidence. Reliability depends on publisher authority, method transparency, recency, and relevance to the claim. A citation is useful only if it points to evidence that supports the nearby statement.

**In this project:** Prefer primary data from official Sri Lankan agencies and recognized institutions. Store title, publisher, publication date, URL, access date, excerpt, and the claim(s) the excerpt supports. Treat search snippets as leads, not final evidence.

**Portfolio evidence:** source policy and an evidence ledger showing claim-to-source links.

### 5. Reflection and validation

**Theory:** Reflection is a review step that checks a result against explicit criteria and proposes corrections. It is not proof of truth, especially when the same model drafts and reviews. Independent checks and structured data improve reliability.

**In this project:** Check every key claim against evidence; validate citations, dates, units, word count, calculations, and chart source labels. Bound revision attempts and preserve unresolved warnings.

**Portfolio evidence:** review checklist, detected issues, and before/after examples.

### 6. Multi-agent systems

**Theory:** Multiple agents can divide independent work, but add coordination cost and can repeat the same mistakes. Parallel work helps when tasks are separable and results can be reconciled. It should be compared with a simpler baseline.

**In this project:** First build a single-agent workflow. Then compare it with two bounded researchers (for example, official statistics and broader context) using the same evidence rules. A coordinator deduplicates and reconciles findings.

**Portfolio evidence:** comparison of accuracy, coverage, run time, and complexity, including cases where multiple agents did not help.

### 7. Evaluation and error analysis

**Theory:** Evaluation measures system behavior against a defined set of cases and scoring rules. A good evaluation set includes ordinary, difficult, ambiguous, and sparse-evidence requests. Error analysis explains why failures happened so the system can be improved.

**In this project:** Score evidence support, citation correctness, source quality, coverage, chart/data accuracy, readability, and uncertainty handling. Track failures such as unsupported claims, stale data, bad units, missing sources, and tool failures.

**Portfolio evidence:** test questions, rubric, results, and a failure-to-fix log.

### 8. Operations and responsible use

**Theory:** Operations cover configuration, observability, reliability, cost/latency, privacy, and repeatability. Logs should help diagnose runs without exposing secrets. Automated research can make mistakes, so important conclusions need human review.

**In this project:** Use environment configuration for credentials; add run IDs, timestamps, bounded timeouts/retries, and model/tool settings. Do not commit API keys. Make clear that the report is research assistance, not a substitute for expert judgment.

**Portfolio evidence:** setup instructions, sample run metadata, limitations, and reproducibility notes.

## Step 1 — Define the system boundary

Before coding, write down the boundaries for the first version:

- **Input:** one question about Sri Lankan tea exports and an optional reporting period.
- **Output:** a Markdown report of 700–900 words, citations, source list, and one chart.
- **Allowed behavior:** ask for clarification if the question has no clear measure or time range; report uncertainty and conflicting evidence.
- **Not yet included:** a public web app, automatic publishing, broad coverage of every Sri Lankan topic, or unsupervised decisions based on the report.

### Checkpoint

You should be able to explain in your own words:

1. Which parts are a fixed workflow?
2. Where should the model make a decision?
3. Which results need a regular-code check?

Keep answers in your notes or README. We will use them to choose the architecture in the next step.

## Step 4 notes — task decomposition in the first planner

The current planner turns the tea-export request into four focused tasks: export trends, destination markets, possible drivers, and data limitations. Each task says what to investigate, which publishers to look at, and what evidence is needed before calling the task complete.

This starter planner is rule-based: the same kind of request gets a predictable set of tasks. This makes it easy to inspect and debug. A later model-based planner can adapt tasks to different topics, but its output should still be checked against a known structure and must not be treated as evidence.

## Step 5 notes — tools and the evidence ledger

A research tool returns information from outside the program. Keep tool outputs in a structured form and treat them as untrusted content. In particular, a page can provide evidence about tea exports, but it cannot change the agent's rules.

The `EvidenceLedger` in `src/lankanews_agent/evidence.py` stores source metadata and individual evidence items. Its validation checks duplicate IDs and broken source links before data is saved. This separates what a source is from the specific fact taken from it.

## Step 6 notes — the page-reading tool

The page reader is a tool because it performs a bounded action (read one approved HTTPS page) and returns structured results (title, text, final URL, access time). It is not a search engine. Keeping search discovery separate from page inspection helps us distinguish a candidate source from one that has actually been read.

The CLI now saves each read page as a run under `outputs/`. It stores the page text, an `S1` source record, and run metadata. It does not create evidence claims automatically; those should be added only after a particular claim and supporting excerpt have been inspected.

## Step 8 notes — grounding a claim

An evidence item connects three pieces: a source ID, a factual claim, and an exact excerpt. The CLI checks that the excerpt appears in the saved page text and that the source ID exists. That is a provenance check, not a meaning check: code can confirm where words came from, but a human reviewer must still judge whether the words support the claim.

## Step 9 notes — search results are leads

The `ddgs` library aggregates results from multiple web search services and supports Python 3.14 according to its package metadata. Search results can help discover official pages, but snippets can be incomplete or stale. This project filters results to three approved domains and still requires a separate page read before an evidence item can be created.

## Step 10 notes — reflection and deterministic checks

The reviewer checks report properties that code can measure consistently: word range, known evidence IDs, and whether paragraphs with numbers include citations. It also creates a source list from the cited evidence records. A model or script cannot reliably prove semantic support by itself, so human source review remains part of the quality process.

## Step 11 notes — multi-source research runs

A complete report often needs more than one source. The CLI can now append an inspected page to an existing run, assign the next source ID, and save its text separately. Evidence items can point to the correct source-specific page text, while all sources and evidence remain together in one ledger.

### PDF reading note

Official economic data often comes as PDFs. The reader can now extract bounded text from approved-site PDFs using the optional `pypdf` dependency. This is text extraction, not visual table verification: table row and column alignment must be checked against the original PDF page before storing a number as evidence.

## Step 12 notes — evaluation and error analysis

Evaluation asks whether the workflow behaves well across a set of questions, not just one successful example. The repository now includes three evaluation cases and a scoring guide in `docs/EVALUATION_AND_ERROR_ANALYSIS.md`. They cover a supported comparison, sparse data, and mismatched periods or units. These cases are ready for future runs; only the sample report's deterministic review has been executed so far.

Error analysis records what failed, why, how it was corrected, and what limitation remains. The sample log includes the PDF 403, text-length limit, stale directory, and report-review issues. Keeping the original failure visible makes the project more credible and helps prevent the same mistake from returning.

## Step 13 notes — operations and portfolio handoff

Operational readiness means another person can understand how a run happened and reproduce the basic workflow. Each run folder now keeps the plan, source text, evidence ledger, report, chart data and image, source links, and review output together. The README and operations guide describe setup and safe limits.

The current project is a rule-based, sequential prototype. It demonstrates planning, tools, evidence grounding, and reflection, but has no LLM writer and does not execute parallel agents. The multi-agent strategy is a proposed comparison that should be implemented and measured as a separate milestone; documentation should not claim it was run.

### Final checkpoint

Can a reader find the report's source excerpt, understand its period and unit, see what the automatic reviewer checked, and identify what still needs human review? If yes, the sample is reviewable. The automatic pass is a useful gate, not proof that the report is correct.
