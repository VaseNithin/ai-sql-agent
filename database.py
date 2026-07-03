"""Database access layer (SQLAlchemy).

Works with MySQL or PostgreSQL - controlled by DB_DIALECT in .env.
"""

from sqlalchemy import create_engine, text

from config import DATABASE_URL, logger

engine = create_engine(DATABASE_URL, pool_pre_ping=True)


def run_sql_query(query: str) -> dict:
    """Execute a validated SQL query and return a structured result."""
    try:
        with engine.connect() as connection:
            result = connection.execute(text(query))

            if result.returns_rows:
                rows = result.fetchall()
                columns = list(result.keys())

                logger.info("SELECT executed | %d row(s) returned", len(rows))

                return {
                    "success": True,
                    "type": "select",
                    "columns": columns,
                    "rows": rows,
                }

            connection.commit()
            affected = result.rowcount

            logger.info("Mutation executed | %d row(s) affected", affected)

            return {
                "success": True,
                "type": "mutation",
                "message": f"Query executed successfully. "
                           f"{affected} row(s) affected.",
            }

    except Exception as exc:  # noqa: BLE001 - surface DB errors to the user
        logger.error("Query failed | %s", exc)
        return {
            "success": False,
            "error": str(exc),
        }
