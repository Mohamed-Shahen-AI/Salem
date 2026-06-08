import pytest

from app.services.validator import (
    validate_surah_number,
    validate_verse_number,
    validate_reciter_id,
    validate_parameters,
    SURAH_DATA,
)


class TestSurahValidation:
    def test_valid_surahs(self):
        for num in [1, 2, 55, 114]:
            assert validate_surah_number(num), f"Surah {num} should be valid"

    def test_invalid_surahs(self):
        for num in [0, -1, 115, 200]:
            assert not validate_surah_number(num), f"Surah {num} should be invalid"

    def test_all_114_surahs_have_data(self):
        assert len(SURAH_DATA) == 114
        for num in range(1, 115):
            assert num in SURAH_DATA, f"Surah {num} missing from data"


class TestVerseValidation:
    def test_valid_verses(self):
        assert validate_verse_number(1, 1)
        assert validate_verse_number(1, 7)
        assert validate_verse_number(2, 1)
        assert validate_verse_number(2, 286)

    def test_verse_out_of_range(self):
        assert not validate_verse_number(1, 8)
        assert not validate_verse_number(1, 0)

    def test_verse_for_invalid_surah(self):
        assert not validate_verse_number(200, 1)

    def test_fatiha_has_7_verses(self):
        assert SURAH_DATA[1][2] == 7

    def test_baqara_has_286_verses(self):
        assert SURAH_DATA[2][2] == 286

    def test_nas_has_6_verses(self):
        assert SURAH_DATA[114][2] == 6


class TestReciterValidation:
    def test_valid_reciters(self):
        for rid in [1, 2, 3, 4, 5]:
            assert validate_reciter_id(rid)

    def test_invalid_reciters(self):
        for rid in [0, 6, -1, 100]:
            assert not validate_reciter_id(rid)


class TestParameterValidation:
    def test_valid_audio_surah(self):
        valid, params, errors = validate_parameters("audio_surah", {"surah_number": 1})
        assert valid
        assert errors == []

    def test_invalid_surah_in_audio_surah(self):
        valid, params, errors = validate_parameters("audio_surah", {"surah_number": 200})
        assert not valid
        assert len(errors) == 1

    def test_valid_audio_verse(self):
        valid, params, errors = validate_parameters(
            "audio_verse", {"surah_number": 2, "verse_number": 5}
        )
        assert valid

    def test_verse_out_of_range(self):
        valid, params, errors = validate_parameters(
            "audio_verse", {"surah_number": 1, "verse_number": 100}
        )
        assert not valid
        assert any("verse_number" in e for e in errors)

    def test_valid_audio_range(self):
        valid, params, errors = validate_parameters(
            "audio_range", {"surah_number": 1, "start_verse": 1, "end_verse": 7}
        )
        assert valid

    def test_audio_range_start_greater_than_end(self):
        valid, params, errors = validate_parameters(
            "audio_range", {"surah_number": 1, "start_verse": 7, "end_verse": 1}
        )
        assert not valid

    def test_valid_switch_theme_light(self):
        valid, params, errors = validate_parameters("switch_theme", {"mode": "light"})
        assert valid

    def test_valid_switch_theme_dark(self):
        valid, params, errors = validate_parameters("switch_theme", {"mode": "dark"})
        assert valid

    def test_invalid_switch_theme(self):
        valid, params, errors = validate_parameters("switch_theme", {"mode": "blue"})
        assert not valid

    def test_valid_switch_reciter(self):
        valid, params, errors = validate_parameters("switch_reciter", {"reciter_id": 2})
        assert valid

    def test_invalid_switch_reciter(self):
        valid, params, errors = validate_parameters("switch_reciter", {"reciter_id": 99})
        assert not valid

    def test_valid_repeat_verse(self):
        valid, params, errors = validate_parameters("repeat_verse", {"count": 3})
        assert valid

    def test_repeat_verse_zero(self):
        valid, params, errors = validate_parameters("repeat_verse", {"count": 0})
        assert not valid

    def test_repeat_verse_too_many(self):
        valid, params, errors = validate_parameters("repeat_verse", {"count": 101})
        assert not valid

    def test_valid_navigation_page(self):
        valid, params, errors = validate_parameters("navigation", {"page": 50})
        assert valid

    def test_valid_navigation_surah(self):
        valid, params, errors = validate_parameters("navigation", {"surah_number": 18})
        assert valid

    def test_invalid_navigation_page(self):
        valid, params, errors = validate_parameters("navigation", {"page": 0})
        assert not valid

    def test_valid_bookmark_verse(self):
        valid, params, errors = validate_parameters(
            "bookmark_verse", {"surah_number": 36, "verse_number": 1}
        )
        assert valid

    def test_unknown_action_passes(self):
        valid, params, errors = validate_parameters("unknown_action", {})
        assert valid
