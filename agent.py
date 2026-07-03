"""AI SQL Agent pipeline (LangGraph).

Flow:  generate_sql -> security_check -> execute_query

The generated SQL is written to app.log for auditing. It is only
printed to the terminal when SHOW_SQL=true in .env (useful for demos).
"""

import re
from typing import TypedDict

from langchain_ollama import OllamaLLM
from langgraph.graph import END, StateGraph

from config import LLM_MODEL, SHOW_SQL, logger
from database import run_sql_query
from memory import get_memory, save_memory
from prompts import build_prompt
from security import mask_sensitive_data, needs_confirmation, validate_query

llm = OllamaLLM(model=LLM_MODEL)


class AgentState(TypedDict):
    user_input: str
    sql_query: str
    result: dict


def _extract_sql(raw_response: str) -> str:
    """Clean the LLM output into a bare SQL string.

    Handles markdown fences (```sql ... ```) and leading labels
    like "SQL:" that models sometimes add.
    """
    text = raw_response.strip()

    # Remove markdown code fences if present
    fence_match = re.search(r"```(?:sql)?\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
    # Keep only the first SQL statement - small models often
    # append commentary after the query
    if ";" in text:
        text = text.split(";", 1)[0] + ";"

    # Strip any inline comments the model added
    text = re.sub(r"--.*", "", text)
    text = re.sub(r"#.*", "", text).strip()

    return text


def generate_sql(state: AgentState) -> dict:
    user_input = state["user_input"]

    prompt = build_prompt(user_input, get_memory())
    response = llm.invoke(prompt)
    sql_query = _extract_sql(response)

    logger.info("User request: %s", user_input)
    logger.info("Generated SQL: %s", sql_query)

    if SHOW_SQL:
        print(f"\n[SQL] {sql_query}")

    return {"sql_query": sql_query}


def security_check(state: AgentState) -> dict:
    query = state["sql_query"]

    is_valid, reason = validate_query(query)
    if not is_valid:
        logger.warning("Query blocked: %s", reason)
        return {
            "result": {
                "success": False,
                "error": f"Query blocked for safety: {reason}",
            }
        }

    if needs_confirmation(query):
        confirm = input(
            "\nThis will modify ALL rows in the table. Continue? (yes/no): "
        )
        if confirm.strip().lower() != "yes":
            logger.info("Operation cancelled by user")
            return {
                "result": {
                    "success": False,
                    "error": "Operation cancelled by user.",
                }
            }

    return state


def execute_query(state: AgentState) -> dict:
    # If the security check already produced a result, skip execution.
    if state.get("result"):
        return state

    result = run_sql_query(state["sql_query"])

    if result["success"] and result.get("type") == "select":
        result["rows"] = mask_sensitive_data(
            result["columns"],
            result["rows"],
        )

    return {"result": result}


# --- Build the LangGraph workflow ---
workflow = StateGraph(AgentState)

workflow.add_node("generate_sql", generate_sql)
workflow.add_node("security_check", security_check)
workflow.add_node("execute_query", execute_query)

workflow.set_entry_point("generate_sql")
workflow.add_edge("generate_sql", "security_check")
workflow.add_edge("security_check", "execute_query")
workflow.add_edge("execute_query", END)

app = workflow.compile()


def run_agent(user_input: str) -> dict:
    response = app.invoke({"user_input": user_input})
    save_memory(user_input)
    return response["result"]
