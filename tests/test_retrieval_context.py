from app.services.retrieval import RetrievedChunk, build_context


def test_build_context_contains_source_labels():
    chunks = [
        RetrievedChunk(1, "a.md", 0, "first text", 0.1),
        RetrievedChunk(2, "b.md", 3, "second text", 0.2),
    ]
    result = build_context(chunks)
    assert "[Source 1]" in result
    assert "filename=a.md" in result
    assert "[Source 2]" in result
