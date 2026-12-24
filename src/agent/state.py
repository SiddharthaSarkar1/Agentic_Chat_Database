from typing import TypedDict, Any, Literal


class SQLAgentState(TypedDict, total=False):
    # Original user input
    question: str

    # Database context
    schema: list[dict]

    # SQL generation
    sql: str
    explanation: str

    # Validation
    is_valid: bool
    retryable: bool
    error: str | None

    # Correction tracking
    generation_attempts: int
    attempt_history: list[dict[str, Any]]

    # Execution
    columns: list[str]
    rows: list[tuple[Any, ...]]
    truncated: bool
    execution_time_ms: float

    # Workflow status
    status: str
