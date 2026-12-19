from datetime import date, timedelta
from database import get_connection


def _summary_for_range(start_date, end_date):
    connection = get_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT COUNT(*) AS total_workouts,
                       COALESCE(SUM(duration_minutes), 0) AS total_duration
                FROM workouts
                WHERE workout_date BETWEEN %s AND %s
                  AND end_time IS NOT NULL
                """,
                (start_date, end_date),
            )
            return cursor.fetchone()
        finally:
            cursor.close()
    finally:
        connection.close()


def get_daily_summary(for_date=None):
    target = for_date or date.today()
    return _summary_for_range(target, target)


def get_weekly_summary(end_date=None):
    target = end_date or date.today()
    return _summary_for_range(target - timedelta(days=6), target)
