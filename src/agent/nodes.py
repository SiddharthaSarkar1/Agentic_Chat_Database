from src.database.schema import (
    get_database_schema,
    format_schema,
)
from src.database.sql_validator import (
    validate_sql,
)
from src.database.sql_executor import (
    SQLExecutionError,
    execute_readonly_sql,
)
from src.llm.sql_generator import (
    generate_sql,
)
from src.llm.sql_repair import (
    repair_sql,
)


# One initial generation plus two correction attempts.
MAX_CORRECTIONS = 2
MAX_GENERATIONS = 1 + MAX_CORRECTIONS


# --------------------------------------------------
# NODE 1: INSPECT SCHEMA
# --------------------------------------------------

def inspect_schema_node(
    state: SQLAgentState,
) -> dict:
    schema = get_database_schema()

    return {
        "schema": schema,
    }


# --------------------------------------------------
# NODE 2: GENERATE INITIAL SQL
# --------------------------------------------------

def generate_sql_node(
    state: SQLAgentState,
) -> dict:
    schema_context = format_schema(
        state["schema"]
    )

    result = generate_sql(
        question=state["question"],
        schema_context=schema_context,
    )

    return {
        "sql": result.sql,
        "explanation": result.explanation,
        "generation_attempts": 1,
        "attempt_history": [],
        "status": "generated",
    }


# --------------------------------------------------
# NODE 3: VALIDATE SQL
# --------------------------------------------------

def validate_sql_node(
    state: SQLAgentState,
) -> dict:

    validation = validate_sql(
        sql=state["sql"],
        schema=state["schema"],
    )

    # Record every validation attempt.
    history = list(
        state.get("attempt_history", [])
    )

    history.append({
        "attempt": state["generation_attempts"],
        "sql": state["sql"],
        "valid": validation.is_valid,
        "error": validation.error,
    })

    return {
        "is_valid": validation.is_valid,
        "retryable": validation.retryable,
        "error": validation.error,
        "attempt_history": history,
        "status": (
            "validated"
            if validation.is_valid
            else "rejected"
        ),
    }


# --------------------------------------------------
# NODE 4: REPAIR SQL
# --------------------------------------------------

def repair_sql_node(
    state: SQLAgentState,
) -> dict:
    """Repair SQL using validator feedback."""

    schema_context = format_schema(
        state["schema"]
    )

    result = repair_sql(
        question=state["question"],
        schema_context=schema_context,
        previous_sql=state["sql"],
        validation_error=(
            state["error"] or "SQL validation failed."
        ),
    )

    return {
        "sql": result.sql,
        "explanation": result.explanation,
        "generation_attempts": (
            state["generation_attempts"] + 1
        ),
        "status": "repaired",
    }


# --------------------------------------------------
# NODE 5: EXECUTE SQL
# --------------------------------------------------

def execute_sql_node(
    state: SQLAgentState,
) -> dict:

    try:
        result = execute_readonly_sql(
            sql=state["sql"],
            max_rows=100,
        )

        return {
            "columns": result.columns,
            "rows": result.rows,
            "truncated": result.truncated,
            "execution_time_ms": (
                result.execution_time_ms
            ),
            "status": "executed",
            "error": None,
        }

    except SQLExecutionError as exc:
        return {
            "status": "execution_failed",
            "error": str(exc),
        }


# --------------------------------------------------
# CONDITIONAL ROUTING
# --------------------------------------------------

def route_after_validation(
    state: SQLAgentState,
) -> Literal["run", "repair", "stop"]:
    """Decide whether to execute, repair, or stop."""

    if state.get("is_valid", False):
        return "run"

    # Only retry eligible validation failures.
    if (
        state.get("retryable", False)
        and state["generation_attempts"] < MAX_GENERATIONS
    ):
        return "repair"

    return "stop"