from langgraph.graph import StateGraph, START, END

from src.agent.state import SQLAgentState
from src.agent.nodes import (
    inspect_schema_node,
    generate_sql_node,
    validate_sql_node,
    repair_sql_node,
    execute_sql_node,
    route_after_validation,
)

def build_graph():

    workflow = StateGraph(SQLAgentState)

    # Register nodes
    workflow.add_node(
        "inspect_schema",
        inspect_schema_node,
    )

    workflow.add_node(
        "generate_sql",
        generate_sql_node,
    )

    workflow.add_node(
        "validate_sql",
        validate_sql_node,
    )

    workflow.add_node(
        "repair_sql",
        repair_sql_node,
    )

    workflow.add_node(
        "execute_sql",
        execute_sql_node,
    )

    # Initial workflow
    workflow.add_edge(
        START,
        "inspect_schema",
    )

    workflow.add_edge(
        "inspect_schema",
        "generate_sql",
    )

    workflow.add_edge(
        "generate_sql",
        "validate_sql",
    )

    # Dynamic routing
    workflow.add_conditional_edges(
        "validate_sql",
        route_after_validation,
        {
            "run": "execute_sql",
            "repair": "repair_sql",
            "stop": END,
        },
    )

    # Correction loop
    workflow.add_edge(
        "repair_sql",
        "validate_sql",
    )

    # Successful execution ends the workflow.
    workflow.add_edge(
        "execute_sql",
        END,
    )

    return workflow.compile()