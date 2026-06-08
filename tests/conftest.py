import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def app():
    from app.main import app
    return app


@pytest.fixture
def client(app):
    with TestClient(app) as c:
        yield c


@pytest.fixture
def sample_commands():
    return [
        ("play surah al-fatiha", "audio_surah", {"surah_number": 1}),
        ("play verse 5 of al-baqara", "audio_verse", {"surah_number": 2, "verse_number": 5}),
        ("play verses 1 to 7 from surah al fatiha", "audio_range", {"surah_number": 1, "start_verse": 1, "end_verse": 7}),
        ("switch to dark mode", "switch_theme", {"mode": "dark"}),
        ("switch to light mode", "switch_theme", {"mode": "light"}),
        ("change reciter to mishary", "switch_reciter", {"reciter_id": 2}),
        ("go to page 50", "navigation", {"page": 50}),
        ("repeat verse 3 times", "repeat_verse", {"count": 3}),
        ("bookmark this verse", "bookmark_verse", {}),
    ]
