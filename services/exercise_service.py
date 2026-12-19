from database import get_connection
import oracledb


def _fetchall_dict(cursor):
    columns = [col[0].lower() for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def add_exercise(name, description="", category_id=None):
    if not name or not name.strip():
        raise ValueError("Exercise name cannot be empty.")

    connection = get_connection()
    try:
        cursor = connection.cursor()
        try:
            new_id = cursor.var(oracledb.NUMBER)
            cursor.execute(
                """
                INSERT INTO exercises (exercise_name, description, category_id)
                VALUES (:1, :2, :3)
                RETURNING exercise_id INTO :4
                """,
                (name.strip(), (description or "").strip(), category_id, new_id),
            )
            connection.commit()
            vals = new_id.getvalue()
            return int(vals[0]) if vals else None
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
    finally:
        connection.close()


def get_all_exercises():
    connection = get_connection()
    try:
        cursor = connection.cursor()
        try:
            cursor.execute(
                """
                SELECT e.exercise_id, e.exercise_name, e.description,
                       e.category_id, c.category_name
                FROM exercises e
                LEFT JOIN categories c ON c.category_id = e.category_id
                ORDER BY e.exercise_name
                """
            )
            return _fetchall_dict(cursor)
        finally:
            cursor.close()
    finally:
        connection.close()


def search_exercise(name):
    if not name or not name.strip():
        return []
    connection = get_connection()
    try:
        cursor = connection.cursor()
        try:
            cursor.execute(
                """
                SELECT exercise_id, exercise_name, description, category_id
                FROM exercises
                WHERE exercise_name LIKE :1
                ORDER BY exercise_name
                """,
                (f"%{name.strip()}%",),
            )
            return _fetchall_dict(cursor)
        finally:
            cursor.close()
    finally:
        connection.close()


def get_categories():
    connection = get_connection()
    try:
        cursor = connection.cursor()
        try:
            cursor.execute(
                "SELECT category_id, category_name FROM categories ORDER BY category_name"
            )
            return _fetchall_dict(cursor)
        finally:
            cursor.close()
    finally:
        connection.close()
