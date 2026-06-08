import pytest

from app.services.parser import _FALLBACK, load_prompt
from app.core.exceptions import AIServiceError


class TestFallback:
    def test_fallback_structure(self):
        assert _FALLBACK["status"] is False
        assert _FALLBACK["action"] is None
        assert _FALLBACK["parameters"] == {}
        assert _FALLBACK["confidence"] == 0.0
        assert _FALLBACK["detected_language"] == "en"

    def test_fallback_immutable(self):
        import copy
        fb = copy.deepcopy(_FALLBACK)
        fb["status"] = True
        assert _FALLBACK["status"] is False


class TestLoadPrompt:
    def test_loads_v1_prompt(self):
        prompt = load_prompt("v1")
        assert "You are a Quran app voice command classifier" in prompt
        assert "al-fatiha=1" in prompt

    def test_raises_on_unknown_version(self):
        with pytest.raises(RuntimeError):
            load_prompt("nonexistent")

    def test_prompt_contains_all_114_surahs(self):
        prompt = load_prompt("v1")
        assert "an-nas=114" in prompt
        assert "al-fatiha=1" in prompt

    def test_prompt_contains_reciters(self):
        prompt = load_prompt("v1")
        assert "Mishary=2" in prompt
        assert "Husary=5" in prompt

    def test_prompt_contains_action_rules(self):
        prompt = load_prompt("v1")
        assert "audio_range" in prompt
        assert "audio_verse" in prompt
        assert "audio_surah" in prompt
        assert "switch_theme" in prompt
        assert "switch_reciter" in prompt
        assert "repeat_verse" in prompt
        assert "bookmark_verse" in prompt
        assert "navigation" in prompt

    def test_prompt_contains_few_shot_examples(self):
        prompt = load_prompt("v1")
        assert "play surah al-fatiha" in prompt
        assert "switch to dark mode" in prompt
        assert "hello" in prompt
