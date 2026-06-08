import pytest
from pydantic import ValidationError

from app.models.schemas import CommandRequest, CommandResponse, ValidAction


class TestCommandRequest:
    def test_valid_english_text(self):
        req = CommandRequest(text="play surah al-fatiha")
        assert req.text == "play surah al-fatiha"

    def test_valid_arabic_text(self):
        req = CommandRequest(text="اقرأ سورة البقرة")
        assert req.text == "اقرأ سورة البقرة"

    def test_valid_mixed_text(self):
        req = CommandRequest(text="play verse 5 from سورة البقرة")
        assert req.text == "play verse 5 from سورة البقرة"

    def test_strips_whitespace(self):
        req = CommandRequest(text="  play surah  ")
        assert req.text == "play surah"

    def test_rejects_empty(self):
        with pytest.raises(ValidationError):
            CommandRequest(text="")

    def test_rejects_too_long(self):
        with pytest.raises(ValidationError):
            CommandRequest(text="x" * 501)

    def test_accepts_max_length(self):
        req = CommandRequest(text="x" * 500)
        assert len(req.text) == 500

    def test_rejects_only_numbers(self):
        with pytest.raises(ValidationError, match="at least one letter"):
            CommandRequest(text="12345")

    def test_rejects_only_symbols(self):
        with pytest.raises(ValidationError, match="at least one letter"):
            CommandRequest(text="!@#$%")

    def test_rejects_control_chars(self):
        with pytest.raises(ValidationError, match="non-printable"):
            CommandRequest(text="play\u0000surah")

    def test_accepts_newlines(self):
        req = CommandRequest(text="play\nsurah")
        assert req.text == "play\nsurah"

    def test_rejects_unicode_symbols_only(self):
        with pytest.raises(ValidationError, match="at least one letter"):
            CommandRequest(text="★♪☀")

    def test_rejects_rtl_override_without_letters(self):
        with pytest.raises(ValidationError):
            CommandRequest(text="\u202E")


class TestCommandResponse:
    def test_valid_response(self):
        resp = CommandResponse(
            status=True,
            action="audio_surah",
            parameters={"surah_number": 1},
            confidence=0.95,
            detected_language="en",
            original_text="play surah al-fatiha",
        )
        assert resp.status is True
        assert resp.action == "audio_surah"

    def test_default_action_none(self):
        resp = CommandResponse(status=False)
        assert resp.action is None
        assert resp.parameters == {}
        assert resp.confidence == 0.0
        assert resp.detected_language == "en"

    def test_rejects_invalid_action(self):
        with pytest.raises(ValidationError):
            CommandResponse(
                status=True,
                action="invalid_action",
            )

    def test_rejects_confidence_over_one(self):
        with pytest.raises(ValidationError):
            CommandResponse(
                status=True,
                action="audio_surah",
                confidence=1.5,
                detected_language="en",
            )

    def test_rejects_negative_confidence(self):
        with pytest.raises(ValidationError):
            CommandResponse(
                status=True,
                action="audio_surah",
                confidence=-0.1,
                detected_language="en",
            )

    def test_rejects_invalid_language(self):
        with pytest.raises(ValidationError):
            CommandResponse(
                status=True,
                action="audio_surah",
                detected_language="fr",
            )

    @pytest.mark.parametrize("action", [
        "audio_surah", "audio_verse", "audio_range",
        "navigation", "switch_theme", "switch_reciter",
        "repeat_verse", "bookmark_verse",
    ])
    def test_all_valid_actions(self, action):
        resp = CommandResponse(
            status=True,
            action=action,
            detected_language="en",
        )
        assert resp.action == action
