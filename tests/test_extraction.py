from app.services.extraction import extract_text


def test_extract_txt():
    assert extract_text("notes.txt", b"hello world") == "hello world"


def test_reject_unknown_extension():
    try:
        extract_text("image.png", b"x")
    except ValueError as exc:
        assert "Supported file types" in str(exc)
    else:
        raise AssertionError("ValueError expected")
