from database import get_connection

SAMPLE_DATA = {
    "Strength": [
        ("Push-ups", "Bodyweight upper-body exercise."),
        ("Squats", "Lower-body strength exercise."),
        ("Bench Press", "Chest-focused weight exercise."),
        ("Plank", "Core stability exercise."),
    ],
    "Cardio": [
        ("Running", "Aerobic running activity."),
        ("Jumping Jacks", "Full-body cardio movement."),
        ("Cycling", "Low-impact cardiovascular activity."),
    ],
    "Flexibility": [
        ("Hamstring Stretch", "Stretch for the back of the thigh."),
        ("Shoulder Stretch", "Stretch for shoulder mobility."),
    ],
}


def seed_data():
    """Insert starter categories and exercises; safe to run repeatedly."""
    connection = get_connection()
    try:
        cursor = connection.cursor()
        try:
            category_ids = {}
            for category_name in SAMPLE_DATA:
                cursor.execute(
                    "SELECT category_id FROM categories WHERE category_name = :1",
                    (category_name,),
                )
                row = cursor.fetchone()
                if row is None:
                    cursor.execute(
                        "INSERT INTO categories (category_name) VALUES (:1)",
                        (category_name,),
                    )
                    cursor.execute(
                        "SELECT category_id FROM categories WHERE category_name = :1",
                        (category_name,),
                    )
                    row = cursor.fetchone()
                category_ids[category_name] = row[0]

            for category_name, exercises in SAMPLE_DATA.items():
                for name, description in exercises:
                    cursor.execute(
                        """
                        SELECT exercise_id FROM exercises
                        WHERE exercise_name = :1
                        """,
                        (name,),
                    )
                    if cursor.fetchone() is None:
                        cursor.execute(
                            """
                            INSERT INTO exercises
                                (exercise_name, description, category_id)
                            VALUES (:1, :2, :3)
                            """,
                            (name, description, category_ids[category_name]),
                        )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
    finally:
        connection.close()


if __name__ == "__main__":
    seed_data()
    print("Starter categories and exercises seeded.")
