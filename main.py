from database import create_database, create_tables, get_connection
from seeders.exercise_seeder import seed_data
from services.exercise_service import (
    add_exercise, get_all_exercises, get_categories, search_exercise
)
from services.workout_service import (
    start_workout, add_exercise_to_workout, complete_workout,
    get_workout_history,
)
from services.progress_service import get_daily_summary, get_weekly_summary
from api.exercise_api import fetch_exercises


def show_exercises(exercises):
    if not exercises:
        print("No exercises found.")
        return
    for item in exercises:
        print(
            f"ID: {item.get('exercise_id', '-')}, "
            f"Name: {item.get('exercise_name', item.get('name', ''))}, "
            f"Category: {item.get('category_name', '-')}"
        )


def import_api_exercises():
    """Fetch and save API exercises as uncategorized exercises."""
    items = fetch_exercises(limit=20)
    if not items:
        print("No API exercises received. Check your internet connection/API.")
        return

    connection = get_connection()
    imported = 0
    try:
        cursor = connection.cursor()
        try:
            for item in items:
                cursor.execute(
                    """
                    MERGE INTO exercises target
                    USING (
                        SELECT
                            :1 AS exercise_name,
                            :2 AS description,
                            :3 AS api_source_id
                        FROM DUAL
                    ) src
                    ON (target.api_source_id = src.api_source_id)
                    WHEN MATCHED THEN
                        UPDATE SET
                            target.exercise_name = src.exercise_name,
                            target.description = src.description
                    WHEN NOT MATCHED THEN
                        INSERT (exercise_name, description, api_source_id)
                        VALUES (src.exercise_name, src.description, src.api_source_id)
                    """,
                    [item["name"], item["description"], item["api_source_id"]],
                )
                imported += 1
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
    finally:
        connection.close()
    print(f"Imported/updated {imported} exercises.")


def display_menu():
    print("\n========== WORKOUT TRACKER ==========")
    print("1. View all exercises")
    print("2. Search exercise")
    print("3. Add new exercise")
    print("4. Import exercises from public API")
    print("5. Start new workout")
    print("6. Add exercise to workout")
    print("7. Complete workout")
    print("8. View workout history")
    print("9. View daily summary")
    print("10. View weekly progress (last 7 days)")
    print("11. Exit")
    print("=====================================")


def main():
    try:
        create_database()
        create_tables()
        seed_data()
    except Exception as error:
        print(f"Database setup failed: {error}")
        print("Check Oracle is running and your .env settings are correct.")
        return

    while True:
        display_menu()
        choice = input("Enter your choice: ").strip()
        try:
            if choice == "1":
                show_exercises(get_all_exercises())
            elif choice == "2":
                show_exercises(search_exercise(input("Exercise name: ")))
            elif choice == "3":
                name = input("Exercise name: ")
                description = input("Description: ")
                categories = get_categories()
                for category in categories:
                    print(f"{category['category_id']}. {category['category_name']}")
                raw_category = input("Category ID (leave blank for none): ").strip()
                category_id = int(raw_category) if raw_category else None
                new_id = add_exercise(name, description, category_id)
                print(f"Exercise added with ID {new_id}.")
            elif choice == "4":
                import_api_exercises()
            elif choice == "5":
                workout_id = start_workout(input("Workout name: "))
                print(f"Workout started. ID: {workout_id}")
            elif choice == "6":
                workout_id = int(input("Workout ID: "))
                exercise_id = int(input("Exercise ID: "))
                sets = int(input("Sets: "))
                reps = int(input("Repetitions per set: "))
                weight = float(input("Weight in kg (0 for bodyweight): "))
                notes = input("Notes (optional): ")
                detail_id = add_exercise_to_workout(
                    workout_id, exercise_id, sets, reps, weight, notes
                )
                print(f"Exercise added. Detail ID: {detail_id}")
            elif choice == "7":
                workout_id = int(input("Workout ID: "))
                duration = complete_workout(workout_id)
                print(f"Workout completed. Duration: {duration} minutes.")
            elif choice == "8":
                for workout in get_workout_history():
                    print(workout)
            elif choice == "9":
                print(get_daily_summary())
            elif choice == "10":
                print(get_weekly_summary())
            elif choice == "11":
                print("Thank you for using Workout Tracker!")
                break
            else:
                print("Please choose a number from 1 to 11.")
        except (ValueError, TypeError) as error:
            print(f"Invalid input: {error}")
        except Exception as error:
            print(f"Operation failed: {error}")


if __name__ == "__main__":
    main()
