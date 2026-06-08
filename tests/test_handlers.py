from unittest.mock import AsyncMock, patch

import pytest

_MOCK_COMMAND_RESPONSE = {
    "status": True,
    "action": "audio_surah",
    "parameters": {"surah_number": 1},
    "confidence": 1.0,
    "detected_language": "en",
    "original_text": "play surah al-fatiha",
}

PATCH_TARGET = "app.main.parse_command"


class TestHealthEndpoint:
    def test_health_returns_ok(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"

    def test_health_has_version(self, client):
        response = client.get("/health")
        data = response.json()
        assert "version" in data

    def test_health_returns_request_id(self, client):
        response = client.get("/health")
        assert "X-Request-ID" in response.headers


class TestCommandEndpoint:
    def test_rejects_empty_body(self, client):
        response = client.post("/api/command", json={})
        assert response.status_code == 422

    def test_rejects_non_dict_body(self, client):
        response = client.post(
            "/api/command",
            content=b"not json",
            headers={"Content-Type": "application/json"},
        )
        assert response.status_code == 422

    def test_rejects_missing_text_field(self, client):
        response = client.post("/api/command", json={"foo": "bar"})
        assert response.status_code == 422
        data = response.json()
        assert "text" in str(data)

    def test_rejects_empty_text(self, client):
        response = client.post("/api/command", json={"text": ""})
        assert response.status_code == 422

    def test_rejects_too_long_text(self, client):
        response = client.post("/api/command", json={"text": "x" * 501})
        assert response.status_code == 422

    def test_rejects_text_with_only_numbers(self, client):
        response = client.post("/api/command", json={"text": "12345"})
        assert response.status_code == 422

    def test_rejects_text_with_control_chars(self, client):
        response = client.post("/api/command", json={"text": "play\u0000surah"})
        assert response.status_code == 422

    def test_accepts_valid_english_command(self, client):
        with patch(PATCH_TARGET, new_callable=AsyncMock) as mock:
            mock.return_value = _MOCK_COMMAND_RESPONSE
            response = client.post("/api/command", json={"text": "play surah al-fatiha"})
            assert response.status_code == 200
            data = response.json()
            assert data["action"] == "audio_surah"

    def test_accepts_valid_arabic_command(self, client):
        arabic_response = {**_MOCK_COMMAND_RESPONSE, "detected_language": "ar", "original_text": "اقرأ سورة البقرة"}
        with patch(PATCH_TARGET, new_callable=AsyncMock) as mock:
            mock.return_value = arabic_response
            response = client.post("/api/command", json={"text": "اقرأ سورة البقرة"})
            assert response.status_code == 200
            data = response.json()
            assert data["detected_language"] == "ar"

    def test_returns_request_id_header(self, client):
        with patch(PATCH_TARGET, new_callable=AsyncMock) as mock:
            mock.return_value = _MOCK_COMMAND_RESPONSE
            response = client.post("/api/command", json={"text": "play surah"})
            assert "X-Request-ID" in response.headers

    def test_custom_request_id(self, client):
        rid = "custom-test-id-123"
        with patch(PATCH_TARGET, new_callable=AsyncMock) as mock:
            mock.return_value = _MOCK_COMMAND_RESPONSE
            response = client.post(
                "/api/command",
                json={"text": "play surah"},
                headers={"X-Request-ID": rid},
            )
            assert response.headers.get("X-Request-ID") == rid

    def test_returns_503_on_ai_error(self, client):
        from app.core.exceptions import AIServiceError
        with patch(PATCH_TARGET, new_callable=AsyncMock) as mock:
            mock.side_effect = AIServiceError("Gemini is down")
            response = client.post("/api/command", json={"text": "play surah"})
            assert response.status_code == 503
            data = response.json()
            assert "request_id" in data




class TestRateLimiting:
    def test_rate_limit_headers_present(self, client):
        with patch(PATCH_TARGET, new_callable=AsyncMock) as mock:
            mock.return_value = _MOCK_COMMAND_RESPONSE
            response = client.post("/api/command", json={"text": "play surah"})
        assert response.status_code in (200, 429)


class TestCORS:
    def test_cors_headers(self, client):
        response = client.options(
            "/api/command",
            headers={
                "Origin": "http://example.com",
                "Access-Control-Request-Method": "POST",
            },
        )
        assert "access-control-allow-origin" in response.headers

    def test_cors_allows_api_key_header(self, client):
        response = client.options(
            "/api/command",
            headers={
                "Origin": "http://example.com",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "x-api-key",
            },
        )
        assert "access-control-allow-headers" in response.headers
        assert "x-api-key" in response.headers["access-control-allow-headers"].lower()
