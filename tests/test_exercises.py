import pytest
from services.exercise_service import add_exercise


def test_add_exercise_rejects_empty_name():
    with pytest.raises(ValueError, match="cannot be empty"):
        add_exercise("", "description")


def test_add_exercise_rejects_whitespace_name():
    with pytest.raises(ValueError, match="cannot be empty"):
        add_exercise("   ", "description")
