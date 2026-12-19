from unittest.mock import Mock, patch
import requests
from api.exercise_api import fetch_exercises


@patch("api.exercise_api.requests.get")
def test_fetch_exercises_parses_results(mock_get):
    response = Mock()
    response.json.return_value = {
        "results": [
            {"id": 12, "name": "Push-up", "description": "Upper body exercise"}
        ]
    }
    response.raise_for_status.return_value = None
    mock_get.return_value = response

    result = fetch_exercises()

    assert result == [{
        "name": "Push-up",
        "description": "Upper body exercise",
        "api_source_id": 12,
    }]


@patch("api.exercise_api.requests.get")
def test_fetch_exercises_handles_network_error(mock_get):
    mock_get.side_effect = requests.RequestException("offline")
    assert fetch_exercises() == []


def test_fetch_exercises_rejects_non_positive_limit():
    import pytest
    with pytest.raises(ValueError):
        fetch_exercises(0)
