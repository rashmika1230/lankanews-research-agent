"""Structured source and evidence records for one research run."""

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path


@dataclass
class Source:
    source_id: str
    title: str
    publisher: str
    url: str
    accessed_date: str
    published_date: str | None = None
    source_type: str = "other"


@dataclass
class EvidenceItem:
    evidence_id: str
    source_id: str
    claim: str
    excerpt: str
    period: str | None = None
    value: float | None = None
    unit: str | None = None
    limitations: str | None = None


@dataclass
class EvidenceLedger:
    sources: list[Source] = field(default_factory=list)
    evidence: list[EvidenceItem] = field(default_factory=list)

    def add_source(self, source: Source) -> None:
        if any(item.source_id == source.source_id for item in self.sources):
            raise ValueError(f"Duplicate source ID: {source.source_id}")
        self.sources.append(source)

    def add_evidence(self, item: EvidenceItem) -> None:
        if any(existing.evidence_id == item.evidence_id for existing in self.evidence):
            raise ValueError(f"Duplicate evidence ID: {item.evidence_id}")
        if not any(source.source_id == item.source_id for source in self.sources):
            raise ValueError(f"Unknown source ID: {item.source_id}")
        self.evidence.append(item)

    def validate(self) -> None:
        """Check record links and basic required fields before writing a report."""
        source_ids = {source.source_id for source in self.sources}
        evidence_ids: set[str] = set()
        for item in self.evidence:
            if item.source_id not in source_ids:
                raise ValueError(f"Evidence {item.evidence_id} refers to missing source {item.source_id}")
            if item.evidence_id in evidence_ids:
                raise ValueError(f"Duplicate evidence ID: {item.evidence_id}")
            evidence_ids.add(item.evidence_id)
            if not item.claim.strip() or not item.excerpt.strip():
                raise ValueError(f"Evidence {item.evidence_id} needs a claim and excerpt")

    def to_dict(self) -> dict[str, list[dict[str, object]]]:
        self.validate()
        return {
            "sources": [asdict(source) for source in self.sources],
            "evidence": [asdict(item) for item in self.evidence],
        }

    @classmethod
    def load(cls, path: str | Path) -> "EvidenceLedger":
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        ledger = cls(
            sources=[Source(**item) for item in raw.get("sources", [])],
            evidence=[EvidenceItem(**item) for item in raw.get("evidence", [])],
        )
        ledger.validate()
        return ledger

    def save(self, path: str | Path) -> None:
        output_path = Path(path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(self.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
