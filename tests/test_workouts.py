import pytest
from services.workout_service import start_workout, add_exercise_to_workout


def test_start_workout_rejects_empty_name():
    with pytest.raises(ValueError, match="cannot be empty"):
        start_workout("  ")


@pytest.mark.parametrize(
    "sets,repetitions,weight",
    [(0, 10, 0), (3, 0, 0), (3, 10, -1)],
)
def test_add_workout_detail_rejects_invalid_values(sets, repetitions, weight):
    with pytest.raises(ValueError):
        add_exercise_to_workout(1, 1, sets, repetitions, weight)
