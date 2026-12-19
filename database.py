import os
import oracledb
from config import DB_CONFIG, ORACLE_CLIENT_DIR

# Enable Thick mode using your installed Oracle 10g client (required for Oracle 10g)
if os.path.isdir(ORACLE_CLIENT_DIR):
    try:
        oracledb.init_oracle_client(lib_dir=ORACLE_CLIENT_DIR)
    except oracledb.ProgrammingError:
        pass


def get_connection(include_database=True):
    """Create and return an Oracle database connection."""
    return oracledb.connect(
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        dsn=DB_CONFIG["dsn"],
    )


def create_database():
    """No-op for Oracle (tables are created in the configured schema/service)."""
    return None


def _execute_if_missing(cursor, object_type, object_name, create_sql):
    """Create a table, sequence, or trigger only if it does not already exist."""
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM user_objects
        WHERE object_type = :1
          AND object_name = :2
        """,
        [object_type.upper(), object_name.upper()],
    )
    if cursor.fetchone()[0] == 0:
        cursor.execute(create_sql)


def create_tables():
    """Create all application tables, sequences, and triggers in Oracle 10g."""
    ddl_objects = [
        (
            "TABLE",
            "categories",
            """
            CREATE TABLE categories (
                category_id NUMBER PRIMARY KEY,
                category_name VARCHAR2(100) NOT NULL UNIQUE
            )
            """,
        ),
        (
            "SEQUENCE",
            "seq_categories",
            "CREATE SEQUENCE seq_categories START WITH 1 INCREMENT BY 1 NOCACHE",
        ),
        (
            "TRIGGER",
            "trg_categories_bi",
            """
            CREATE TRIGGER trg_categories_bi
            BEFORE INSERT ON categories
            FOR EACH ROW
            BEGIN
                IF :NEW.category_id IS NULL THEN
                    SELECT seq_categories.NEXTVAL INTO :NEW.category_id FROM DUAL;
                END IF;
            END;
            """,
        ),
        (
            "TABLE",
            "exercises",
            """
            CREATE TABLE exercises (
                exercise_id NUMBER PRIMARY KEY,
                exercise_name VARCHAR2(150) NOT NULL,
                description CLOB,
                category_id NUMBER NULL,
                api_source_id NUMBER NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                CONSTRAINT fk_exercise_category
                    FOREIGN KEY (category_id) REFERENCES categories(category_id)
                    ON DELETE SET NULL
            )
            """,
        ),
        (
            "SEQUENCE",
            "seq_exercises",
            "CREATE SEQUENCE seq_exercises START WITH 1 INCREMENT BY 1 NOCACHE",
        ),
        (
            "TRIGGER",
            "trg_exercises_bi",
            """
            CREATE TRIGGER trg_exercises_bi
            BEFORE INSERT ON exercises
            FOR EACH ROW
            BEGIN
                IF :NEW.exercise_id IS NULL THEN
                    SELECT seq_exercises.NEXTVAL INTO :NEW.exercise_id FROM DUAL;
                END IF;
            END;
            """,
        ),
        (
            "TABLE",
            "workouts",
            """
            CREATE TABLE workouts (
                workout_id NUMBER PRIMARY KEY,
                workout_name VARCHAR2(150) NOT NULL,
                workout_date DATE NOT NULL,
                start_time TIMESTAMP NOT NULL,
                end_time TIMESTAMP NULL,
                duration_minutes NUMBER DEFAULT 0 NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
        ),
        (
            "SEQUENCE",
            "seq_workouts",
            "CREATE SEQUENCE seq_workouts START WITH 1 INCREMENT BY 1 NOCACHE",
        ),
        (
            "TRIGGER",
            "trg_workouts_bi",
            """
            CREATE TRIGGER trg_workouts_bi
            BEFORE INSERT ON workouts
            FOR EACH ROW
            BEGIN
                IF :NEW.workout_id IS NULL THEN
                    SELECT seq_workouts.NEXTVAL INTO :NEW.workout_id FROM DUAL;
                END IF;
            END;
            """,
        ),
        (
            "TABLE",
            "workout_details",
            """
            CREATE TABLE workout_details (
                detail_id NUMBER PRIMARY KEY,
                workout_id NUMBER NOT NULL,
                exercise_id NUMBER NOT NULL,
                sets NUMBER NOT NULL,
                repetitions NUMBER NOT NULL,
                weight_kg NUMBER(8, 2) DEFAULT 0 NOT NULL,
                notes VARCHAR2(500) NULL,
                CONSTRAINT fk_detail_workout
                    FOREIGN KEY (workout_id) REFERENCES workouts(workout_id)
                    ON DELETE CASCADE,
                CONSTRAINT fk_detail_exercise
                    FOREIGN KEY (exercise_id) REFERENCES exercises(exercise_id)
            )
            """,
        ),
        (
            "SEQUENCE",
            "seq_workout_details",
            "CREATE SEQUENCE seq_workout_details START WITH 1 INCREMENT BY 1 NOCACHE",
        ),
        (
            "TRIGGER",
            "trg_workout_details_bi",
            """
            CREATE TRIGGER trg_workout_details_bi
            BEFORE INSERT ON workout_details
            FOR EACH ROW
            BEGIN
                IF :NEW.detail_id IS NULL THEN
                    SELECT seq_workout_details.NEXTVAL INTO :NEW.detail_id FROM DUAL;
                END IF;
            END;
            """,
        ),
    ]

    connection = get_connection()
    try:
        cursor = connection.cursor()
        try:
            for object_type, object_name, create_sql in ddl_objects:
                _execute_if_missing(cursor, object_type, object_name, create_sql)
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
    finally:
        connection.close()


if __name__ == "__main__":
    create_database()
    create_tables()
    print("Database and tables are ready.")