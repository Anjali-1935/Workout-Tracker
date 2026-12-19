from datetime import datetime
from database import get_connection


def start_workout(workout_name):
    if not workout_name or not workout_name.strip():
        raise ValueError("Workout name cannot be empty.")

    started = datetime.now().replace(microsecond=0)
    connection = get_connection()
    try:
        cursor = connection.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO workouts (workout_name, workout_date, start_time)
                VALUES (%s, %s, %s)
                """,
                (workout_name.strip(), started.date(), started),
            )
            connection.commit()
            return cursor.lastrowid
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
    finally:
        connection.close()


def add_exercise_to_workout(workout_id, exercise_id, sets, repetitions,
                            weight_kg=0, notes=""):
    if sets <= 0 or repetitions <= 0 or weight_kg < 0:
        raise ValueError("Sets and repetitions must be positive; weight cannot be negative.")

    connection = get_connection()
    try:
        cursor = connection.cursor()
        try:
            cursor.execute(
                "SELECT end_time FROM workouts WHERE workout_id = %s",
                (workout_id,),
            )
            workout = cursor.fetchone()
            if workout is None:
                raise ValueError("Workout does not exist.")
            if workout[0] is not None:
                raise ValueError("Cannot add exercises to a completed workout.")

            cursor.execute(
                """
                INSERT INTO workout_details
                    (workout_id, exercise_id, sets, repetitions, weight_kg, notes)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (workout_id, exercise_id, sets, repetitions, weight_kg, notes),
            )
            connection.commit()
            return cursor.lastrowid
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
    finally:
        connection.close()


def complete_workout(workout_id):
    ended = datetime.now().replace(microsecond=0)
    connection = get_connection()
    try:
        cursor = connection.cursor()
        try:
            cursor.execute(
                "SELECT start_time, end_time FROM workouts WHERE workout_id = %s",
                (workout_id,),
            )
            workout = cursor.fetchone()
            if workout is None:
                raise ValueError("Workout does not exist.")
            start_time, end_time = workout
            if end_time is not None:
                raise ValueError("Workout has already been completed.")

            duration = max(0, int((ended - start_time).total_seconds() // 60))
            cursor.execute(
                """
                UPDATE workouts
                SET end_time = %s, duration_minutes = %s
                WHERE workout_id = %s
                """,
                (ended, duration, workout_id),
            )
            connection.commit()
            return duration
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
    finally:
        connection.close()


def get_workout_history():
    connection = get_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT workout_id, workout_name, workout_date, start_time,
                       end_time, duration_minutes
                FROM workouts
                ORDER BY start_time DESC
                """
            )
            return cursor.fetchall()
        finally:
            cursor.close()
    finally:
        connection.close()
