from app.core.config import settings
from app.services.ai import AIService


def test_mock_embedding_is_deterministic(monkeypatch):
    monkeypatch.setattr(settings, "mock_ai", True)
    service = AIService()
    first = service.embed(["hello"])[0]
    second = service.embed(["hello"])[0]
    assert first == second
    assert len(first) == settings.embedding_dimensions


def test_mock_answer(monkeypatch):
    monkeypatch.setattr(settings, "mock_ai", True)
    service = AIService()
    assert "mock answer" in service.answer("q", "context")
