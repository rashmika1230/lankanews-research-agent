"""Small, inspectable research-plan data structures and first-version planner."""

from dataclasses import asdict, dataclass


@dataclass
class ResearchTask:
    task_id: str
    question: str
    source_targets: list[str]
    completion_condition: str


def create_plan(question: str, period: str | None = None) -> list[ResearchTask]:
    """Create a starter plan for tea-export research.

    This is deliberately rule-based for the first version. Later, a model can
    suggest a plan, while validation keeps the output within this task shape.
    """
    period_text = period or "the latest available reporting period"
    return [
        ResearchTask(
            task_id="T1",
            question=f"To answer this question — {question} — what were Sri Lanka's tea export volume and value for {period_text}, and how did they compare with the previous comparable period?",
            source_targets=["Sri Lanka Tea Board", "Sri Lanka Customs", "Central Bank of Sri Lanka"],
            completion_condition="Find inspected figures for the period and a comparable earlier period, with units and publication dates.",
        ),
        ResearchTask(
            task_id="T2",
            question=f"Which destination markets were most important for Sri Lankan tea exports in {period_text}?",
            source_targets=["Sri Lanka Tea Board", "Sri Lanka Customs"],
            completion_condition="Find a source that reports destination markets and explains whether the measure is value or volume.",
        ),
        ResearchTask(
            task_id="T3",
            question=f"What documented factors may help explain changes in tea export performance during {period_text}?",
            source_targets=["Sri Lanka Tea Board", "Department of Census and Statistics", "Central Bank of Sri Lanka"],
            completion_condition="Find evidence for at least one relevant factor, or record that the available evidence is insufficient.",
        ),
        ResearchTask(
            task_id="T4",
            question=f"What limitations should readers know about the export data for {period_text}?",
            source_targets=["Original data publisher", "Central Bank of Sri Lanka"],
            completion_condition="Record the reporting period, units, provisional status if stated, and any gaps or conflicts.",
        ),
    ]


def plan_as_dicts(question: str, period: str | None = None) -> list[dict[str, object]]:
    """Return a JSON-friendly representation of the plan."""
    return [asdict(task) for task in create_plan(question, period)]

