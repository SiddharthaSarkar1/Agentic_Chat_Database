import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from src.llm.model import llm, llm_local
from src.llm.prompts import GENERATE_SYSTEM_PROMPT, REPAIR_SYSTEM_PROMPT

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


class SQLDraft(BaseModel):
    """
    Structured output from the SQL generator.
    """

    sql: str = Field(
        description=(
            "One SQLite SELECT query. Return an empty string if the question cannot be answered using the schema."
        )
    )
    explanation: str = Field(
        description=(
            "A brief explanation of the SQL query or why the question cannot be answered."
        )
    )


def generate_sql(question: str, schema_context: str) -> SQLDraft:
    """
    Generate SQL without executing it.
    """

    # Ask the model to return a structured response
    structured_llm = llm.with_structured_output(SQLDraft, method="json_schema")

    messages = [
        ("system", GENERATE_SYSTEM_PROMPT.format(schema_context=schema_context)),
        ("human", question),
    ]

    result = structured_llm.invoke(messages)

    if not isinstance(result, SQLDraft):
        raise TypeError("The model did not return a valid SQLDraft.")

    return result
