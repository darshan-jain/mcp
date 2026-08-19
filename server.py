
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from mcp.server import MCPServer


# Initialize MCP server
mcp = MCPServer("Employee Leave Tracker - Postgres")


# PostgreSQL connection string
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/postgres",
)


def get_db_connection():
    """Establish a connection to PostgreSQL."""
    return psycopg2.connect(
        DATABASE_URL,
        cursor_factory=RealDictCursor,
    )


@mcp.tool()
def get_remaining_leaves(identifier: str) -> str:
    """
    Fetch remaining leaves for an employee from PostgreSQL.

    Args:
        identifier: Employee ID, full/partial name, or email.
    """
    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
            SELECT
                employee_id,
                name,
                email,
                remaining_leaves
            FROM employees
            WHERE CAST(employee_id AS TEXT) = %s
               OR LOWER(email) = LOWER(%s)
               OR LOWER(name) LIKE LOWER(%s)
        """

        search_pattern = f"%{identifier}%"

        cursor.execute(
            query,
            (
                identifier,
                identifier,
                search_pattern,
            ),
        )

        results = cursor.fetchall()

        if not results:
            return f"No employee found matching '{identifier}'."

        if len(results) > 1:
            matches = ", ".join(
                f"{row['name']} (ID: {row['employee_id']})"
                for row in results
            )

            return (
                f"Multiple employees found: {matches}. "
                "Please specify an exact ID or email."
            )

        employee = results[0]

        return (
            f"Employee {employee['name']} "
            f"(ID: {employee['employee_id']}, "
            f"Email: {employee['email']}) has "
            f"{employee['remaining_leaves']} remaining leave(s)."
        )

    except psycopg2.Error as exc:
        return f"Database error: {exc}"

    except Exception as exc:
        return f"Unexpected error: {exc}"

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()


if __name__ == "__main__":
    mcp.run(transport="stdio")

