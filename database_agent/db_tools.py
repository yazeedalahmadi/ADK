import os
import psycopg2
import sqlparse
from dotenv import load_dotenv

load_dotenv()


def is_safe_select(query: str) -> bool:
    """
    Allows only one read-only SELECT query.
    Blocks INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE, etc.
    """
    parsed = sqlparse.parse(query)

    if len(parsed) != 1:
        return False

    statement = parsed[0]
    first_token = statement.token_first(skip_cm=True)

    if not first_token:
        return False

    if first_token.value.upper() != "SELECT":
        return False

    blocked_words = {
        "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE",
        "TRUNCATE", "GRANT", "REVOKE", "COPY", "CALL", "EXECUTE"
    }

    upper_query = query.upper()

    for word in blocked_words:
        if word in upper_query:
            return False

    return True


def execute_sql(query: str) -> dict:
    """
    Execute a safe read-only PostgreSQL SELECT query against the Amazon RDS database.

    Args:
        query: A PostgreSQL SELECT query.

    Returns:
        A dictionary containing either query results or an error message.
    """

    query = query.strip()

    if not is_safe_select(query):
        return {
            "status": "error",
            "message": "Only one read-only SELECT query is allowed."
        }

    try:
        connection = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT", "5432"),
            database=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            connect_timeout=10,
        )

        with connection:
            with connection.cursor() as cursor:
                cursor.execute("SET statement_timeout = 10000;")
                cursor.execute(query)

                columns = [desc[0] for desc in cursor.description]
                rows = cursor.fetchall()

                return {
                    "status": "success",
                    "columns": columns,
                    "rows": rows[:100],
                    "row_count": len(rows),
                    "note": "Only the first 100 rows are returned."
                }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

    finally:
        try:
            connection.close()
        except Exception:
            pass