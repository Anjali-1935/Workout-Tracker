import requests

API_URL = "https://wger.de/api/v2/exerciseinfo/"


def fetch_exercises(limit=20):
    """Fetch exercise information from wger. Returns [] if the API is unavailable."""
    if limit <= 0:
        raise ValueError("Limit must be greater than zero.")

    try:
        response = requests.get(API_URL, params={"limit": limit}, timeout=15)
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, ValueError):
        return []

    exercises = []
    for item in payload.get("results", []):
        translations = item.get("translations") or []
        name = item.get("name")
        description = item.get("description", "")

        # wger exerciseinfo entries may expose translated names/descriptions.
        if translations:
            preferred = translations[0]
            name = name or preferred.get("name")
            description = description or preferred.get("description", "")

        if name:
            exercises.append({
                "name": name.strip(),
                "description": description or "",
                "api_source_id": item.get("id"),
            })
    return exercises
