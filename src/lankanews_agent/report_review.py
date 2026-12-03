"""Deterministic checks for a draft report and its evidence citations."""

from dataclasses import asdict, dataclass
import re
from pathlib import Path

from lankanews_agent.evidence import EvidenceLedger

CITATION_PATTERN = re.compile(r"\[(E\d+)\]")
WORD_PATTERN = re.compile(r"[A-Za-z0-9]+(?:['’][A-Za-z0-9]+)*")
REFERENCE_HEADING = re.compile(r"^#{1,3}\s+(sources|references)\s*$", re.IGNORECASE | re.MULTILINE)


@dataclass
class ReportReview:
    word_count: int
    citation_ids: list[str]
    unknown_citations: list[str]
    numeric_paragraphs_without_citations: list[str]
    within_word_range: bool
    has_valid_citation: bool
    has_no_unknown_citations: bool
    numeric_paragraphs_cited: bool
    human_review_required: bool = True

    @property
    def passed_automatic_checks(self) -> bool:
        return all((
            self.within_word_range,
            self.has_valid_citation,
            self.has_no_unknown_citations,
            self.numeric_paragraphs_cited,
        ))

    def to_dict(self) -> dict[str, object]:
        result = asdict(self)
        result["passed_automatic_checks"] = self.passed_automatic_checks
        return result


def _report_body(markdown: str) -> str:
    match = REFERENCE_HEADING.search(markdown)
    if match:
        markdown = markdown[:match.start()]
    return markdown


def review_markdown(markdown: str, ledger: EvidenceLedger,
                    minimum_words: int = 700, maximum_words: int = 900) -> ReportReview:
    ledger.validate()
    body = _report_body(markdown)
    citation_ids = sorted(set(CITATION_PATTERN.findall(body)), key=lambda item: int(item[1:]))
    evidence_ids = {item.evidence_id for item in ledger.evidence}
    unknown_citations = [item for item in citation_ids if item not in evidence_ids]
    words = WORD_PATTERN.findall(body)
    numeric_without_citations = []
    for paragraph in re.split(r"\n\s*\n", body):
        cleaned = paragraph.strip()
        if cleaned and re.search(r"\d", cleaned) and not CITATION_PATTERN.search(cleaned):
            numeric_without_citations.append(cleaned[:240])

    return ReportReview(
        word_count=len(words),
        citation_ids=citation_ids,
        unknown_citations=unknown_citations,
        numeric_paragraphs_without_citations=numeric_without_citations,
        within_word_range=minimum_words <= len(words) <= maximum_words,
        has_valid_citation=bool(citation_ids),
        has_no_unknown_citations=not unknown_citations,
        numeric_paragraphs_cited=not numeric_without_citations,
    )


def render_references(markdown: str, ledger: EvidenceLedger) -> str:
    """Create a traceable reference list for evidence IDs cited in the draft."""
    body = _report_body(markdown)
    citation_ids = sorted(set(CITATION_PATTERN.findall(body)), key=lambda item: int(item[1:]))
    evidence_by_id = {item.evidence_id: item for item in ledger.evidence}
    source_by_id = {item.source_id: item for item in ledger.sources}
    lines = ["## Sources", ""]
    for evidence_id in citation_ids:
        item = evidence_by_id.get(evidence_id)
        if item is None:
            lines.append(f"- [{evidence_id}] Unknown evidence ID; review required.")
            continue
        source = source_by_id[item.source_id]
        lines.append(
            f"- [{evidence_id}] {item.claim} {source.publisher}, *{source.title}*. "
            f"[Source]({source.url}) (accessed {source.accessed_date})."
        )
    if not citation_ids:
        lines.append("- No evidence citations found in the draft.")
    return "\n".join(lines) + "\n"


def review_run(run_dir: str | Path, minimum_words: int = 700,
               maximum_words: int = 900) -> tuple[ReportReview, Path, Path]:
    folder = Path(run_dir)
    draft_path = folder / "draft.md"
    ledger_path = folder / "evidence_ledger.json"
    if not draft_path.is_file() or not ledger_path.is_file():
        raise ValueError("Run folder must contain draft.md and evidence_ledger.json")
    draft = draft_path.read_text(encoding="utf-8")
    ledger = EvidenceLedger.load(ledger_path)
    result = review_markdown(draft, ledger, minimum_words, maximum_words)
    review_path = folder / "review.json"
    references_path = folder / "source_references.md"
    import json
    review_path.write_text(json.dumps(result.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    references_path.write_text(render_references(draft, ledger), encoding="utf-8")
    return result, review_path, references_path
