import os
from pathlib import Path
from dotenv import load_dotenv
from dotenv import load_dotenv

from src.llm.model import llm, llm_local
from src.llm.prompts import GENERATE_SYSTEM_PROMPT, REPAIR_SYSTEM_PROMPT

from src.llm.sql_generator import SQLDraft

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


def repair_sql(
    question: str, schema_content: str, previous_sql: str, validation_error: str
) -> SQLDraft:
    """
    Ask LLM to repair a rejected SQL query
    """

    structured_llm = llm.with_structured_output(SQLDraft, content="json_schema")

    repair_request = f"""
    ORIGINAL USER QUESTION:
    {question}

    DATABASE SCHEMA:
    {schema_context}

    PREVIOUS SQL:
    {previous_sql}

    VALIDATION ERROR:
    {validation_error}

    Generate a corrected SQLite SELECT query.
    """

    messages = [("system", GENERATE_SYSTEM_PROMPT), ("human", repair_request)]

    result = structured_llm.invoke(messages)

    if not isinstance(result, SQLDraft):
        raise RuntimeError("The model did not return a valid SQLDraft.")

    return result
