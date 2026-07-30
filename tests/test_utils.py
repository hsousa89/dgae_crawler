from app.utils import normalize_url


def test_normalize_url():

    assert normalize_url("https://example.com/") == "https://example.com"

    assert normalize_url("https://example.com#a") == "https://example.com"

    assert normalize_url(" https://example.com ") == "https://example.com"
