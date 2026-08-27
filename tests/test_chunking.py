from app.services.chunking import chunk_text, normalize_text


def test_normalize_text():
    assert normalize_text("Hello   world\n\n\n\nNext") == "Hello world\n\nNext"


def test_chunking_overlap_and_limits():
    text = " ".join(f"word{i}" for i in range(500))
    chunks = chunk_text(text, chunk_size=300, overlap=50)
    assert len(chunks) > 1
    assert all(len(chunk) <= 300 for chunk in chunks)


def test_small_text_is_one_chunk():
    assert chunk_text("small document", 100, 10) == ["small document"]
